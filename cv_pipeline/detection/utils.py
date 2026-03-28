"""Utility helpers for detection labels, NMS, and drawing."""

from typing import Dict, List, Tuple

import cv2
import numpy as np

RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
SUITS = ["c", "d", "h", "s"]
CLASS_LABELS = [f"{r}{s}" for s in SUITS for r in RANKS]
CLASS_TO_ID: Dict[str, int] = {label: idx for idx, label in enumerate(CLASS_LABELS)}


def draw_detections(frame: np.ndarray, detections: List[dict]) -> np.ndarray:
    """Draw detection boxes and labels.

    Args:
        frame: BGR frame.
        detections: Detection dicts with `bbox` and `label` fields.

    Returns:
        Annotated frame copy.
    """
    output = frame.copy()
    for det in detections:
        x1, y1, x2, y2 = map(int, det["bbox"])
        cv2.rectangle(output, (x1, y1), (x2, y2), (0, 255, 0), 2)
        cv2.putText(output, det["label"], (x1, max(0, y1 - 10)), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
    return output


def clip_bbox(bbox: Tuple[float, float, float, float], width: int, height: int) -> Tuple[int, int, int, int]:
    """Clip bbox to frame boundaries.

    Args:
        bbox: (x1, y1, x2, y2).
        width: Frame width.
        height: Frame height.

    Returns:
        Clipped integer bbox.
    """
    x1, y1, x2, y2 = bbox
    return (max(0, int(x1)), max(0, int(y1)), min(width - 1, int(x2)), min(height - 1, int(y2)))
