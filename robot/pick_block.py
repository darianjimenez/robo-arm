import argparse
import time
from funrobo_hiwonder.drivers.v36.servo_cmd import getServoPulse, setServoPulse
from block_detector import detect_block
from table_map import load_homography, pixel_to_table
from kinematics import inverse_kinematics

# Joint positions in degrees
# Format: [J1, J2, J3, J4, J5, gripper]
START_POSE = [0, 30, 75, -85, 0, -120]
GRIPPER_OPEN = -120
GRIPPER_CLOSED = -15


def read_joint_values():
    """Read servo positions and convert to degrees"""
    angles = []

    # Read servos in reverse order to match joint order
    for servo_id in range(6, 0, -1):
        pulse = getServoPulse(servo_id)
        angles.append(pulse * 240 / 1000 - 120)
    return angles


def move_to(target):
    """Move the arm to needed joint angles"""
    start = read_joint_values()  # Read current joint positions

    # Calculate movement duration (s)
    max_rotation = max(abs(t - s) for t, s in zip(target, start))
    duration = max(1, max_rotation / 30)

    # Send target positions to each servo
    for i in range(6):
        servo_id = 6 - i
        angle = target[i]
        # Convert degrees to servo pulses
        pulse = int((angle + 120) * 1000 / 240)
        setServoPulse(servo_id, pulse, int(duration * 1000))
    time.sleep(duration + 0.5)  # Wait for the arm to stop moving


def main():
    """Find a block and pick it up"""
    parser = argparse.ArgumentParser()
    parser.add_argument("--color")
    parser.add_argument("--home", action="store_true")
    args = parser.parse_args()

    # Move to starting position
    move_to(START_POSE)
    if args.home:
        return

    # Find block pixel coordinates
    pixel = detect_block(args.color)

    # Account for block not being found
    if pixel is None:
        print("Block not found")
        return

    # Convert pixels to centimeters
    H = load_homography()
    forward, left = pixel_to_table(H, pixel)
    print("Block is at: ", forward, left)

    grasp, _ = inverse_kinematics(forward, left, 1)  # stop 1cm above table

    if grasp is None:
        print("Block is out of reach")
        return

    print("Grasp:", grasp)

    # Pick up the block
    move_to(grasp + [GRIPPER_OPEN])
    move_to(grasp + [GRIPPER_CLOSED])
    move_to(START_POSE[:5] + [GRIPPER_CLOSED])
    print("Pickup complete")


if __name__ == "__main__":
    main()
