import cv2
import numpy as np

POSE_CONNECTIONS = [
    (11, 13), (13, 15),  # Left arm
    (12, 14), (14, 16),  # Right arm
    (11, 12),            # Shoulders
    (11, 23), (12, 24),  # Torso
    (23, 25), (25, 27),  # Left leg
    (24, 26), (26, 28),  # Right leg
    (23, 24)             # Hips
]


COLORS = {
    "default": (255, 255, 255),
    "highlight": (0, 255, 0),
}


def draw_stylized_skeleton(landmarks, image_shape):
    """
    Draws a stylized skeleton on a black canvas.
    """
    canvas = np.zeros((image_shape[0], image_shape[1], 3), dtype=np.uint8)

    for pt in landmarks:
        cv2.circle(canvas, (int(pt[0]), int(pt[1])), 5, COLORS["highlight"], -1)

    for connection in POSE_CONNECTIONS:
        p1 = landmarks[connection[0]]
        p2 = landmarks[connection[1]]
        cv2.line(canvas, (int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1])), COLORS["default"], 2)

    return canvas











