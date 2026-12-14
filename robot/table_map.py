import cv2
import numpy as np

# Measured pixel coordinates (x, y)
PIXELS = np.float32([
    [115, 175],
    [323, 164],
    [502, 152],
    [62, 355],
    [305, 368],
    [543, 356]
])

# Physical coordinates in cm (forward, side to side)
# Relative to robot perspective: right = neg, left = pos
TABLE = np.float32([
    [35, 15],
    [35, 0],
    [35, -15],
    [20, 15],
    [20, 0],
    [20, -15]
])

def load_homography():
    """Calculate homography matrix from calibration points"""
    H, _ = cv2.findHomography(PIXELS, TABLE)
    return H


def pixel_to_table(H, pixel):
    """Convert a pixel coordinate into physical distances"""
    point = np.float32([[pixel]])
    return tuple(cv2.perspectiveTransform(point, H)[0, 0].tolist())

# Test
if __name__ == "__main__":
    H = load_homography()
    print("Homography matrix: ", H)
    print("Test position: ", pixel_to_table(H, (200, 200)))
