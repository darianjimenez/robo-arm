"""
File to detect RGB cubes, draw bounding box, and find coordinates
"""

import cv2
import numpy as np


def find_coordinates(color, frame):
    # Get RGB values
    b = frame[:, :, 0]
    g = frame[:, :, 1]
    r = frame[:, :, 2]

    # Find RGB pixels
    colors = {
        "red": (r > g * 1.2) & (r > b * 1.2),
        "green": (g > r * 1.2) & (g > b * 1.2),
        "blue": (b > r * 1.2) & (b > g * 1.2),
    }

    contours, _ = cv2.findContours(
        np.uint8(colors[color]), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE
    )

    # Find largest valid contour
    contours = [c for c in contours if cv2.contourArea(c) >= 50]
    if not contours:
        return None
    contour = max(contours, key=cv2.contourArea)

    # Find center of cube
    x, y, w, h = cv2.boundingRect(contour)
    cx = x + w // 2
    cy = y + h // 2

    # Draw bounding box and center point
    cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
    cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1)

    # cv2.imwrite("detected_block.png", frame)
    # cv2.imwrite("mask.png", np.uint8(colors[color]) * 255)

    return cx, cy


def detect_block(color):
    camera = cv2.VideoCapture(0)

    for _ in range(30):  # Let camera exposure adjust
        camera.read()
    ret, frame = camera.read()
    camera.release()

    if not ret:
        return None

    cx, cy = find_coordinates(color, frame)

    cv2.circle(frame, (cx, cy), 5, (0, 255, 0), -1)

    return cx, cy


if __name__ == "__main__":
    color = input("Enter a color: ").lower()
    print("Block center: ", detect_block(color))
