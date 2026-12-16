import argparse
import time
import math
import cv2
from funrobo_hiwonder.drivers.v36.servo_cmd import getServoPulse, setServoPulse
from block_detector import detect_block
from table_map import load_homography, pixel_to_table
from kinematics import inverse_kinematics

# Joint positions in degrees
# Format: [J1, J2, J3, J4, J5, gripper]
START_POSE = [0, 30, 75, -85, 0, -120]
DROP_POSE = [90, -80, 0, -40, 0]
GRIPPER_OPEN = -120
GRIPPER_CLOSED = -15


def read_joint_values():
    """Read servo positions and convert to degrees

    Arguments:

    Returns:
        angles: list of current servos angles
    """
    angles = []

    # Read servos in reverse order to match joint order
    for servo_id in range(6, 0, -1):
        pulse = getServoPulse(servo_id)
        angles.append(pulse * 240 / 1000 - 120)
    return angles


def move_to(target):
    """Move the arm to needed joint angles. This function will take in the target joint values
    and move the servos to the target position.

    Arguments:
        target: list of joint angles of each servo
    Returns:
        None:
    """
    start = read_joint_values()

    # Calculate movement duration (s)
    max_rotation = max(abs(t - s) for t, s in zip(target, start))
    duration = max(1, max_rotation / 60)

    # Send target positions to each servo
    for i in range(6):
        servo_id = 6 - i
        angle = target[i]
        # Convert degrees to servo pulses
        pulse = int((angle + 120) * 1000 / 240)
        setServoPulse(servo_id, pulse, int(duration * 1000))
    time.sleep(duration + 0.5)  # Wait for the arm to stop moving


def check_grasp():
    """Check if the gripper is holding a block

    Arguments:
        None

    Returns:
        boolean: true/false statement about gripper open/closed position
    """
    gripper = read_joint_values()[-1]
    print("Gripper angle:", gripper)
    if gripper < GRIPPER_CLOSED - 6:
        return True
    return False


def get_block_angle(H, contour):
    """Calculate block orientation. This function will calculate the angle of the block.

    Arguments:
        H: homography matrix
        contour: boundary of points for a block
    Returns:
        angle: angle in degrees of a block
    """
    points = cv2.perspectiveTransform(contour.astype("float32"), H)

    # Find rotated bounding box
    rect = cv2.minAreaRect(points)
    box = cv2.boxPoints(rect)
    edge = box[1] - box[0]
    angle = math.degrees(math.atan2(edge[1], edge[0]))

    return angle


def main():
    """Find a block and pick it up"""
    parser = argparse.ArgumentParser()
    parser.add_argument("--color")
    parser.add_argument("--home", action="store_true")
    parser.add_argument(
        "--position",
        choices=["closest", "farthest", "left", "right"],
        default="closest",
    )
    args = parser.parse_args()

    # Move to starting position
    move_to(START_POSE)
    if args.home:
        return

    for attempt in range(3):
        # Find block pixel coordinates
        pixels = detect_block(args.color)

        # Account for block not being found
        if not pixels:
            print("Block not found")
            return

        # Convert pixels to centimeters
        H = load_homography()
        blocks = []

        for cx, cy, contour in pixels:
            forward, left = pixel_to_table(H, (cx, cy))
            angle = get_block_angle(H, contour)
            blocks.append((forward, left, angle))
            print("Detected block: ", forward, left, angle)

        # Select block based on position
        if args.position in ["closest", "farthest"]:
            blocks.sort(key=lambda block: math.hypot(block[0], block[1]))
        elif args.position in ["left", "right"]:
            blocks.sort(key=lambda block: block[1])

        if args.position in ["closest", "right"]:
            forward, left, angle = blocks[0]
        else:
            forward, left, angle = blocks[-1]

        print("Block is at: ", forward, left)

        grasp, _ = inverse_kinematics(forward, left, 1)  # stop 1cm above table

        if grasp is None:
            print("Block is out of reach")
            return

        gripper_rotation = angle - grasp[0]  # Account for base rotating
        gripper_rotation = (gripper_rotation + 45) % 90 - 45
        grasp[4] = -gripper_rotation
        print("Grasp: ", grasp)

        # Pick up the block
        move_to(grasp + [GRIPPER_OPEN])
        move_to(grasp + [GRIPPER_CLOSED])

        if check_grasp():
            print("Block grabbed")
            break

        print("Failed to grab block")
        move_to(grasp + [GRIPPER_OPEN])
        move_to(START_POSE)

    else:
        print("Failed to grab block 3 times")
        return

    move_to(START_POSE[:5] + [GRIPPER_CLOSED])

    if not check_grasp():
        move_to(START_POSE)
        return

    move_to(DROP_POSE + [GRIPPER_CLOSED])
    move_to(DROP_POSE + [GRIPPER_OPEN])
    move_to(START_POSE)
    print("Pickup complete")


if __name__ == "__main__":
    main()
