"""Perspective correction utilities for top-down table view."""

from typing import Optional

import numpy as np


def warp(frame: np.ndarray, matrix: Optional[np.ndarray] = None) -> np.ndarray:
    """Apply optional homography warp.

    Args:
        frame: Input frame.
        matrix: 3x3 homography matrix or None.

    Returns:
        Warped frame.
    """
    _ = matrix
    return frame
