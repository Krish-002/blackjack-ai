"""Model loading and frame-level card detection using Ultralytics YOLO."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List

import numpy as np

try:
    from ultralytics import YOLO
except Exception:  # pragma: no cover - optional dependency in lightweight test envs.
    YOLO = None


class CardDetector:
    """YOLO-based detector wrapper with safe fallback behavior.

    Args:
        model_path: Path to YOLO checkpoint.
        conf_threshold: Confidence threshold.
    """

    def __init__(self, model_path: str, conf_threshold: float = 0.25) -> None:
        self.model_path = model_path
        self.conf_threshold = conf_threshold
        self.model: Any = None

    def load(self) -> None:
        """Load model from disk when Ultralytics is available.

        Returns:
            None.
        """
        if YOLO is None:
            self.model = None
            return
        candidate = Path(self.model_path)
        if not candidate.exists():
            self.model = None
            return
        self.model = YOLO(str(candidate))

    def detect(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """Run card detection on one frame.

        Args:
            frame: Input BGR frame.

        Returns:
            List of detection dictionaries with bbox/label/confidence.
        """
        if self.model is None:
            return []

        results = self.model.predict(frame, conf=self.conf_threshold, verbose=False)
        output: List[Dict[str, Any]] = []
        if not results:
            return output

        result = results[0]
        names = getattr(result, "names", {})
        boxes = getattr(result, "boxes", None)
        if boxes is None:
            return output

        xyxy = boxes.xyxy.cpu().numpy() if hasattr(boxes.xyxy, "cpu") else np.array(boxes.xyxy)
        conf = boxes.conf.cpu().numpy() if hasattr(boxes.conf, "cpu") else np.array(boxes.conf)
        cls = boxes.cls.cpu().numpy() if hasattr(boxes.cls, "cpu") else np.array(boxes.cls)

        for idx in range(len(xyxy)):
            class_id = int(cls[idx])
            label = names.get(class_id, str(class_id)) if isinstance(names, dict) else str(class_id)
            output.append(
                {
                    "bbox": [float(v) for v in xyxy[idx].tolist()],
                    "label": str(label),
                    "confidence": float(conf[idx]),
                }
            )
        return output
