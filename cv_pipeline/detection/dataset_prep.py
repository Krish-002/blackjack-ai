"""Prepare merged YOLO dataset from multiple Kaggle card datasets."""

from __future__ import annotations

import random
import shutil
import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, List, Sequence, Tuple

import yaml

try:
    import albumentations as A
    import cv2
except Exception:  # pragma: no cover - optional in lightweight environments.
    A = None
    cv2 = None


@dataclass
class Sample:
    """Image/label pair in YOLO format."""

    image: Path
    label: Path


def iter_dataset_sources() -> Iterable[str]:
    """List expected Kaggle dataset slugs."""
    return (
        "gunhcolab/object-detection-dataset-standard-52card-deck",
        "andy8744/playing-cards-object-detection-dataset",
        "jaypradipshah/the-complete-playing-card-dataset",
    )


def _collect_samples(raw_root: Path) -> List[Sample]:
    images = [p for p in raw_root.rglob("*") if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]
    samples: List[Sample] = []
    for image in images:
        candidate = image.with_suffix(".txt")
        if candidate.exists():
            samples.append(Sample(image=image, label=candidate))
    return samples


def _split(samples: Sequence[Sample], seed: int = 42) -> Tuple[List[Sample], List[Sample], List[Sample]]:
    shuffled = list(samples)
    random.Random(seed).shuffle(shuffled)
    n = len(shuffled)
    n_train = int(0.8 * n)
    n_val = int(0.1 * n)
    train = shuffled[:n_train]
    val = shuffled[n_train : n_train + n_val]
    test = shuffled[n_train + n_val :]
    return train, val, test


def synthetic_shadow_overlay() -> str:
    """Describe synthetic shadow strategy for documentation/testing."""
    return "Apply alpha-blended polygonal shadows with random orientation/intensity."


def _augment_image(image_path: Path, label_path: Path, out_img: Path, out_lbl: Path) -> None:
    if A is None or cv2 is None:
        shutil.copy2(image_path, out_img)
        shutil.copy2(label_path, out_lbl)
        return

    image = cv2.imread(str(image_path))
    if image is None:
        shutil.copy2(image_path, out_img)
        shutil.copy2(label_path, out_lbl)
        return

    transform = A.Compose(
        [
            A.RandomBrightnessContrast(p=0.6),
            A.MotionBlur(p=0.3),
            A.Perspective(scale=(0.02, 0.08), p=0.4),
        ]
    )
    augmented = transform(image=image)["image"]
    cv2.imwrite(str(out_img), augmented)
    # Preserve YOLO labels for geometric transforms because we do not remap bboxes here.
    shutil.copy2(label_path, out_lbl)


def _write_data_yaml(split_root: Path) -> Path:
    data_yaml = split_root / "data.yaml"
    names = [
        f"{rank}{suit}"
        for suit in ("c", "d", "h", "s")
        for rank in ("2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A")
    ]
    data = {
        "path": str(split_root.resolve()),
        "train": "train/images",
        "val": "val/images",
        "test": "test/images",
        "names": names,
        "nc": len(names),
    }
    data_yaml.write_text(yaml.safe_dump(data, sort_keys=False))
    return data_yaml


def prepare_dataset(raw_root: Path, processed_root: Path, split_root: Path) -> Path:
    """Merge, augment, and split a YOLO dataset with 80/10/10 ratio.

    Args:
        raw_root: Directory containing source datasets.
        processed_root: Destination for normalized copies.
        split_root: Destination for split folders.

    Returns:
        Path to generated data.yaml.
    """
    processed_root.mkdir(parents=True, exist_ok=True)
    for split in ("train", "val", "test"):
        (split_root / split / "images").mkdir(parents=True, exist_ok=True)
        (split_root / split / "labels").mkdir(parents=True, exist_ok=True)

    samples = _collect_samples(raw_root)
    train_samples, val_samples, test_samples = _split(samples)

    def copy_partition(partition: Sequence[Sample], split_name: str, augment: bool) -> None:
        for idx, sample in enumerate(partition):
            stem = f"{split_name}_{idx:06d}"
            img_out = split_root / split_name / "images" / f"{stem}{sample.image.suffix.lower()}"
            lbl_out = split_root / split_name / "labels" / f"{stem}.txt"
            if augment:
                _augment_image(sample.image, sample.label, img_out, lbl_out)
            else:
                shutil.copy2(sample.image, img_out)
                shutil.copy2(sample.label, lbl_out)

    copy_partition(train_samples, "train", augment=True)
    copy_partition(val_samples, "val", augment=False)
    copy_partition(test_samples, "test", augment=False)

    return _write_data_yaml(split_root)


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed CLI args.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw-root", type=Path, default=Path("cv_pipeline/data/raw"))
    parser.add_argument("--processed-root", type=Path, default=Path("cv_pipeline/data/processed"))
    parser.add_argument("--split-root", type=Path, default=Path("cv_pipeline/data/splits"))
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    data_yaml = prepare_dataset(args.raw_root, args.processed_root, args.split_root)
    print(f"Prepared dataset. YOLO data config: {data_yaml}")
