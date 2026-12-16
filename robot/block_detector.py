"""
File to detect RGB cubes, draw bounding box, and find coordinates
"""

import cv2
import numpy as np


def find_coordinates(color, frame):
    """
    Function to find centers coordinates of each blocks with a specific target color (red, blue, green) jin a given frame.

    Creates contour of each blob that has a red target color and finds the center x and y positions.

    Arguments:
        color: string representing a color (red,green,blue)
        frame: frame of video stream

    Returns:
        blocks: 2D list, where each index is a block of target color -- and contains its properties (center x,y, and contour)
    """
    # Get RGB values
    b = frame[:, :, 0]
    g = frame[:, :, 1]
    r = frame[:, :, 2]

    # Find RGB pixels
    colors = {
        "red": (r > g * 1.2) & (r > b * 1.2) & (r > 120),
        "green": (g > r * 1.2) & (g > b * 1.2) & (g > 60),
        "blue": (b > r * 1.2) & (b > g * 1.2) & (b > 80),
    }

    contours, _ = cv2.findContours(
        np.uint8(colors[color]), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE
    )

    # Find largest valid contour
    contours = [c for c in contours if cv2.contourArea(c) >= 300]
    blocks = []

    for contour in contours:
        # Find center of cube
        x, y, w, h = cv2.boundingRect(contour)
        cx = x + w // 2
        cy = y + h // 2

        blocks.append((cx, cy, contour))

        # Draw bounding box and center point
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # Draw aligned bounding box
        rect = cv2.minAreaRect(contour)
        box = cv2.boxPoints(rect)
        box = np.int32(box)
        cv2.drawContours(frame, [box], 0, (255, 0, 0), 2)

        cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1)

    cv2.imwrite("detected_block.png", frame)
    cv2.imwrite("mask.png", np.uint8(colors[color]) * 255)

    return blocks


def detect_block(color):
    """
    Function that detects the block from live camera feed based on a specified target color. This function
    will return 2D list of, where each index is a block of target color -- and contains its properties (center x,y, and contour)

    Argument:
        color: target color as a string

    Returns:
        None
    """
    camera = cv2.VideoCapture(0)

    for _ in range(30):  # Let camera exposure adjust
        camera.read()
    ret, frame = camera.read()
    camera.release()

    if not ret:
        return []

    return find_coordinates(color, frame)


if __name__ == "__main__":
    color = input("Enter a color: ").lower()
    print("Block center: ", detect_block(color))
