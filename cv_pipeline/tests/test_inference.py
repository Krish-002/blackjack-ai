"""Smoke tests for detector interface behavior."""

import numpy as np

from cv_pipeline.detection.inference import CardDetector


def test_detector_load_and_detect_output_format() -> None:
    detector = CardDetector("dummy.pt")
    detector.load()
    detections = detector.detect(np.zeros((64, 64, 3), dtype=np.uint8))
    assert isinstance(detections, list)
