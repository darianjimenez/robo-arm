import glob, os, torch
from depth_anything_3.api import DepthAnything3
from matplotlib import pyplot as plt
import numpy as np
import cv2
import open3d as o3d

# used to create mask: https://www.geeksforgeeks.org/python/masking-in-python-opencv/

device = torch.device("cuda")
model = DepthAnything3.from_pretrained("depth-anything/DA3METRIC-LARGE")
model = model.to(device=device)
EDGE_TRIM_PIXELS = 3
MIN_BLOB_AREA = 50
SENSOR_WIDTH_MM = 1920 * 0.0027  # GC2083
FOCAL_MM = 3.42
BLOCK_SIZE_M = 0.0275


def _as_homogeneous44(ext: np.ndarray) -> np.ndarray:
    """
    Accept (4,4) or (3,4) extrinsic parameters, return (4,4) homogeneous matrix.
    """
    if ext.shape == (4, 4):
        return ext
    if ext.shape == (3, 4):
        H = np.eye(4, dtype=ext.dtype)
        H[:3, :4] = ext
        return H
    raise ValueError(f"extrinsic must be (4,4) or (3,4), got {ext.shape}")


def depths_to_world_points_with_colors(
    depth: np.ndarray,
    K: np.ndarray,
    ext_w2c: np.ndarray,
    images_u8: np.ndarray,
    conf: np.ndarray | None,
    conf_thr: float,
) -> tuple[np.ndarray, np.ndarray]:
    """
    For each frame, transform (u,v,1) through K^{-1} to get rays,
    multiply by depth to camera frame, then use (w2c)^{-1} to transform to world frame.
    Simultaneously extract colors.
    """
    N, H, W = depth.shape
    us, vs = np.meshgrid(np.arange(W), np.arange(H))
    ones = np.ones_like(us)
    pix = np.stack([us, vs, ones], axis=-1).reshape(-1, 3)  # (H*W,3)

    pts_all, col_all = [], []

    for i in range(N):
        d = depth[i]  # (H,W)
        valid = np.isfinite(d) & (d > 0)
        if conf is not None:
            valid &= conf[i] >= conf_thr
        if not np.any(valid):
            continue

        d_flat = d.reshape(-1)
        vidx = np.flatnonzero(valid.reshape(-1))

        K_inv = np.linalg.inv(K[i])  # (3,3)
        c2w = np.linalg.inv(_as_homogeneous44(ext_w2c[i]))  # (4,4)

        rays = K_inv @ pix[vidx].T  # (3,M)
        Xc = rays * d_flat[vidx][None, :]  # (3,M)
        Xc_h = np.vstack([Xc, np.ones((1, Xc.shape[1]))])
        Xw = (c2w @ Xc_h)[:3].T.astype(np.float32)  # (M,3)

        cols = images_u8[i].reshape(-1, 3)[vidx].astype(np.uint8)  # (M,3)

        pts_all.append(Xw)
        col_all.append(cols)

    if len(pts_all) == 0:
        return np.zeros((0, 3), dtype=np.float32), np.zeros((0, 3), dtype=np.uint8)

    return np.concatenate(pts_all, 0), np.concatenate(col_all, 0)


def predict_3D_position(image):

    prediction = model.inference([image])
    depth = prediction.depth
    N, H, W = depth.shape

    focal_px = FOCAL_MM * W / SENSOR_WIDTH_MM
    K = np.array(
        [[focal_px, 0, W / 2], [0, focal_px, H / 2], [0, 0, 1]], dtype=np.float32
    )[None]
    ext = np.eye(4, dtype=np.float32)[None]
    depth_m = depth * focal_px / 300.0

    points, colors = depths_to_world_points_with_colors(
        depth_m, K, ext, prediction.processed_images, None, 0.0
    )

    if points.shape[0] == 0:
        return None, None

    return points, colors, prediction.processed_images[0]


def find_red_points(color_map):
    """
    Find the biggest red blob in an (H, W, 3) uint8 image.
    Returns an (H, W) uint8 mask (255 = block) or None.
    """
    # linearize array
    img = np.ascontiguousarray(color_map, dtype=np.uint8)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

    # define bounds of red color and find the mask with the color
    red_low = cv2.inRange(hsv, (0, 120, 70), (10, 255, 255))
    red_high = cv2.inRange(hsv, (170, 120, 70), (180, 255, 255))
    mask = cv2.bitwise_or(red_low, red_high)

    # Find all the separate red blobs and keep the biggest
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # return none if there are no red contours
    if len(contours) == 0:
        return None

    # otherwise, get the largest contour
    biggest = max(contours, key=cv2.contourArea)

    # check if countour is large enough
    if cv2.contourArea(biggest) < MIN_BLOB_AREA:
        return None

    # get blob mask
    block_mask = np.zeros_like(mask)
    cv2.drawContours(block_mask, [biggest], -1, 255, thickness=cv2.FILLED)

    return block_mask


def find_block_center(point_map, block_mask):
    """
    Get the 3D center of the block from its points.
    point_map can be flat (H*W, 3) or a grid (H, W, 3).
    Returns (center_xyz, center_pixel) or (None, None).
    """
    if block_mask is None:
        return None, None

    print(f"the point_map is {point_map.shape}")

    # print(f"block_mask: {type(block_mask[0][0])}")

    xs, ys = np.where(block_mask > 0)
    print(f"The pixel coordinates are {(xs, ys)}")
    # xs, ys = np.where(mask) != True
    cx, cy = np.median(xs), np.median(ys)

    coordinates = point_map[int(cx * block_mask.shape[0] + cy)]

    m = cv2.moments(block_mask)
    center_pixel = (int(m["m10"] / m["m00"]), int(m["m01"] / m["m00"]))

    return coordinates, center_pixel


def find_block_center_from_size(block_mask):
    """Figure out how far an object is using focal length distance formula since we know
    that the block itself is 2.75 cm.
    """
    if block_mask is None:
        return None, None

    H, W = block_mask.shape
    focal_px = FOCAL_MM * W / SENSOR_WIDTH_MM

    # find rows where block is in block mask
    rows, cols = np.nonzero(block_mask)
    top, bottom = rows.min(), rows.max()

    # measure widths for each row of block mask and find median of block mask
    front_rows = range(top + (bottom - top) // 3, bottom + 1)
    widths = [np.ptp(cols[rows == r]) + 1 for r in front_rows if np.any(rows == r)]
    width_px = float(np.median(widths))

    print(f"the pixel width is {width_px}")

    # used distance formula to find depth
    z = focal_px * BLOCK_SIZE_M / width_px
    m = cv2.moments(block_mask)
    u, v = m["m10"] / m["m00"], m["m01"] / m["m00"]
    x = (u - W / 2) / focal_px * z
    y = (v - H / 2) / focal_px * z

    return np.array([x, y, z]), (int(u), int(v))


def find_object(image):
    # declare  camera values
    gc2083_w = 1920 * 0.0027
    focal_mm = 3.42
    model_input_width = 504
    focal_px = (focal_mm * model_input_width) / gc2083_w

    # receive point map and processed image
    point_map, color_map, processed_image = predict_3D_position(image)

    display = np.ascontiguousarray(processed_image, dtype=np.uint8).copy()
    # display = cv2.cvtColor(display, )

    block_mask = find_red_points(processed_image)
    center_xyz, center_pixels = find_block_center(point_map, block_mask)

    if center_xyz is not None:
        x, y, z = center_xyz

        return x, y, z
    # print(f"the center_xyz is {center_pixels}")


def run_point_cloud():
    cap = cv2.VideoCapture(0)
    WINDOW = "Depth Detection"
    cv2.namedWindow(WINDOW)
    gc2083_w = 1920 * 0.0027
    focal_mm = 3.42
    model_input_width = 504
    focal_px = (focal_mm * model_input_width) / gc2083_w

    while cap.isOpened():
        success, frame = cap.read()
        if not success:
            break

        point_map, color_map, processed_image = predict_3D_position(frame)

        display = np.ascontiguousarray(processed_image, dtype=np.uint8).copy()
        # display = cv2.cvtColor(display, )

        block_mask = find_red_points(processed_image)
        center_xyz, center_pixels = find_block_center(point_map, block_mask)
        # print(f"the center_xyz is {center_pixels}")

        if center_xyz is not None:
            x, y, z = center_xyz

            print(f"Block center: x={x:.3f}  y={y:.3f}  z={z:.3f}")
            # display = block_mask

            # Draw a dot on the block and write its 3D position
            cv2.circle(display, center_pixels, 5, (0, 255, 0), -1)
            label = f"({x:.2f}, {y:.2f}, {z:.2f})"
            cv2.putText(
                display,
                label,
                (center_pixels[0], center_pixels[1]),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.5,
                (0, 255, 0),
                1,
            )
        else:
            cv2.putText(
                display,
                "No red block found",
                (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 0, 255),
                2,
            )

        cv2.imshow(WINDOW, display)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


def main():
    run_point_cloud()


if __name__ == "__main__":
    main()
