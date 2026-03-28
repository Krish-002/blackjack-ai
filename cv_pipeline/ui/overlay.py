"""OpenCV HUD rendering for detections, counts, and strategic actions."""

from typing import List

import cv2
import numpy as np


def draw(frame: np.ndarray, detections: List[dict], running_count: int, true_count: float, action: str, bet_units: int) -> np.ndarray:
    """Render dashboard overlays on frame.

    Args:
        frame: Input BGR frame.
        detections: Detected/tracked card records.
        running_count: Running Hi-Lo count.
        true_count: True count.
        action: Suggested action.
        bet_units: Suggested bet size.

    Returns:
        Annotated frame.
    """
    canvas = frame.copy()
    for det in detections:
        x1, y1, x2, y2 = map(int, det.get("bbox", [0, 0, 0, 0]))
        label = det.get("label", "?")
        cv2.rectangle(canvas, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(canvas, label, (x1, max(10, y1 - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

    cv2.putText(canvas, f"RC: {running_count:+d} | TC: {true_count:+.1f}", (20, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

    color_map = {"HIT": (0, 255, 0), "STAND": (0, 0, 255), "DOUBLE": (255, 0, 0), "SPLIT": (0, 255, 255)}
    h, w = canvas.shape[:2]
    action_color = color_map.get(action, (255, 255, 255))
    cv2.putText(canvas, action, (w // 2 - 80, h - 40), cv2.FONT_HERSHEY_SIMPLEX, 1.4, action_color, 3)
    cv2.putText(canvas, f"Bet: {bet_units} units", (w - 240, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    return canvas
