import math
import cv2


def calculate_angle(a, b, c):
    """
    Calculate angle between three points (in degrees).
    Points must be in (x, y) format.
    a: first point (e.g., hip)
    b: middle point (e.g., knee)
    c: end point (e.g., ankle)
    """
    try:
        # Convert points to vectors
        ab = (a[0] - b[0], a[1] - b[1])
        cb = (c[0] - b[0], c[1] - b[1])

        # Calculate angle in radians
        dot_product = ab[0] * cb[0] + ab[1] * cb[1]
        mag_ab = math.hypot(ab[0], ab[1])
        mag_cb = math.hypot(cb[0], cb[1])

        angle_rad = math.acos(dot_product / (mag_ab * mag_cb + 1e-6))
        angle_deg = math.degrees(angle_rad)

        return int(angle_deg)
    except:
        return 0


def normalize_angle_to_percent(angle, min_angle=60, max_angle=170):
    """
    Normalize joint angle to a 0–100% range for progress bar.
    """
    angle = max(min(angle, max_angle), min_angle)
    percent = int((angle - min_angle) / (max_angle - min_angle) * 100)
    return percent


def draw_progress_bar(frame, angle, min_angle=60, max_angle=170):
    """
    Draw horizontal progress bar based on current angle.
    """
    percent = normalize_angle_to_percent(angle, min_angle, max_angle)
    bar_width = int((percent / 100) * 300)

    cv2.rectangle(frame, (40, 130), (340, 170), (200, 200, 200), 2)
    cv2.rectangle(frame, (40, 130), (40 + bar_width, 170), (0, 200, 0), -1)
    cv2.putText(frame, f"Progress: {percent}%", (40, 125),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (50, 50, 50), 2)
