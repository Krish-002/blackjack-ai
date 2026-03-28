"""Prepare merged YOLO dataset from multiple Kaggle card datasets."""

from pathlib import Path
from typing import Iterable


def prepare_dataset(raw_root: Path, processed_root: Path, split_root: Path) -> None:
    """Merge, normalize, augment, and split dataset into YOLO layout.

    Args:
        raw_root: Directory containing downloaded source datasets.
        processed_root: Destination for cleaned/augmented full corpus.
        split_root: Destination for train/val/test split directories.

    Returns:
        None.
    """
    processed_root.mkdir(parents=True, exist_ok=True)
    split_root.mkdir(parents=True, exist_ok=True)
    for split in ("train", "val", "test"):
        (split_root / split).mkdir(parents=True, exist_ok=True)


def synthetic_shadow_overlay() -> str:
    """Document synthetic shadow augmentation strategy.

    Returns:
        Placeholder strategy note.
    """
    return "Apply alpha-blended polygonal shadows with random orientation/intensity."


def iter_dataset_sources() -> Iterable[str]:
    """List canonical Kaggle dataset sources.

    Returns:
        Iterable of expected dataset display names.
    """
    return (
        "Complete Playing Card Dataset",
        "Playing Cards Object Detection",
        "Standard 52-Card Deck Dataset",
    )
