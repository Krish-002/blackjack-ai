"""Model loading and single-frame detection helpers."""

from typing import Any, Dict, List

import numpy as np


class CardDetector:
    """Simple detector wrapper interface.

    Args:
        model_path: Path to model checkpoint file.
    """

    def __init__(self, model_path: str) -> None:
        self.model_path = model_path
        self.model: Any = None

    def load(self) -> None:
        """Load detection model backend.

        Returns:
            None.
        """
        self.model = "loaded"

    def detect(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """Run detection on one frame.

        Args:
            frame: Input BGR frame.

        Returns:
            List of detection dictionaries.
        """
        _ = frame
        return []
