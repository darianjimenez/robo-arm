import math

# Arm measurements on hiwonder in cm
SHOULDER_HEIGHT = 12.9
UPPER_ARM_LENGTH = 9.9
FOREARM_LENGTH = 9.5
TOOL_LENGTH = 16.0
ELBOW_OFFSET = 5 # Account for elbow being a bit offset when arm is set to straight

JOINT_LIMITS = [
    (-120, 120),
    (-120, 120),
    (-120, 120),
    (-120, 120),
    (-120, 120)
]

def forward_kinematics(joints):
    """
    Calculate gripper position and pitch from joint angles
    """
    # Calculate angle of each arm segment
    shoulder_angle = -joints[1]
    forearm_angle = shoulder_angle + joints[2] + ELBOW_OFFSET
    tool_angle = forearm_angle - joints[3]

    reach = 0
    height = SHOULDER_HEIGHT

    # Add the horizontal and vertical distance of each segment
    for length, angle in [(UPPER_ARM_LENGTH, shoulder_angle),
                          (FOREARM_LENGTH, forearm_angle),
                          (TOOL_LENGTH, tool_angle)]:
        angle = math.radians(angle)
        reach += length * math.sin(angle)
        height += length * math.cos(angle)

    # Account for the base rotating
    yaw = math.radians(joints[0])
    forward = reach * math.cos(yaw)
    left = reach * math.sin(yaw)

    # Return final position
    return forward, left, height, tool_angle - 90 # Subtract 90 to convert pitch


def inverse_kinematics(forward, left, height):
    """
    Calculate joint angles to reach block position in cm
    """
    # Calculate how much the base has to move and the  distance to the block
    j1 = math.degrees(math.atan2(left, forward))
    distance = math.hypot(forward, left)

    for pitch in range(90, -1, -1): # Find steepest reachable gripper pitch
        tool_angle = math.radians(90 + pitch)

        # Calculate the required wrist position
        wrist_x = distance - TOOL_LENGTH * math.sin(tool_angle)
        wrist_y = height - TOOL_LENGTH * math.cos(tool_angle) - SHOULDER_HEIGHT

        distance_s_to_w = math.hypot(wrist_x, wrist_y) # Dist from shoulder to wrist

        min_reach = abs(UPPER_ARM_LENGTH - FOREARM_LENGTH)
        max_reach = UPPER_ARM_LENGTH + FOREARM_LENGTH
        # Skip unreachable wrist positions
        if distance_s_to_w < min_reach or distance_s_to_w > max_reach:
            continue

        # Calculate elbow and shoulder angles w/ law of cosines
            # c^2 = a^2 + b^2 - 2abcos(C)
        # Solving for elbow bend
        elbow_bend = math.pi - math.acos(
            (UPPER_ARM_LENGTH**2 + FOREARM_LENGTH**2 - distance_s_to_w**2)
            / (2 * UPPER_ARM_LENGTH * FOREARM_LENGTH)
        )
        # Solving for C to get angle btwn upper arm and shoulder-wrist line
        shoulder_offset = math.acos(
            (UPPER_ARM_LENGTH**2 + distance_s_to_w**2 - FOREARM_LENGTH**2)
            / (2 * UPPER_ARM_LENGTH * distance_s_to_w)
        )
        # Calculate shoulder angle relative to vertical
        shoulder_angle = math.atan2(wrist_x, wrist_y) - shoulder_offset
        # Use shoulder angle and elbow bend to get forearm angle
        forearm_angle = shoulder_angle + elbow_bend

        # Convert the calculated angles into angles for servos
        j2 = -math.degrees(shoulder_angle)
        j3 = math.degrees(elbow_bend) - ELBOW_OFFSET
        j4 = math.degrees(forearm_angle - tool_angle)
        # TODO: Implement wrist roll adjustment for offset blocks?
        joints = [j1, j2, j3, j4, 0] # wrist roll always = 0

        # Check joints are within limits before returning solution
        if all(lo <= j <= hi for j, (lo, hi) in zip(joints, JOINT_LIMITS)):
            return [round(j, 2) for j in joints], pitch

    return None, None


if __name__ == "__main__":
    # Test inverse kinematics
    joints, pitch = inverse_kinematics(20, 10, 1)
    print("Joint Angles: ", joints)
    print("Forward Kinematics Result: ", forward_kinematics(joints))
