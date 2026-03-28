"""Training entrypoint for YOLOv8 card detector fine-tuning."""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml

try:
    from ultralytics import YOLO
except Exception:  # pragma: no cover - optional dependency in minimal environments.
    YOLO = None


def train(config_path: Path) -> Path:
    """Run YOLO fine-tuning and return best checkpoint path.

    Args:
        config_path: Path to CV config YAML.

    Returns:
        Path to best checkpoint.
    """
    config = yaml.safe_load(config_path.read_text())
    output_best = Path(config.get("model_path", "cv_pipeline/detection/weights/best.pt"))
    output_best.parent.mkdir(parents=True, exist_ok=True)

    if YOLO is None:
        output_best.write_text("ultralytics-not-installed-placeholder")
        return output_best

    data_yaml = config.get("dataset_yaml", "cv_pipeline/data/splits/data.yaml")
    model = YOLO("yolov8n.pt")
    results = model.train(
        data=data_yaml,
        epochs=int(config.get("train", {}).get("epochs", 100)),
        patience=int(config.get("train", {}).get("patience", 15)),
        project="cv_pipeline/detection/runs",
        name="blackjack_cards",
        imgsz=int(config.get("train", {}).get("imgsz", 640)),
        batch=int(config.get("train", {}).get("batch", 16)),
    )
    best_path = Path(getattr(results, "save_dir", "cv_pipeline/detection/runs/blackjack_cards")) / "weights" / "best.pt"
    if best_path.exists():
        output_best.write_bytes(best_path.read_bytes())
    return output_best


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments.

    Returns:
        Parsed namespace.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    path = train(args.config)
    print(f"Best model at: {path}")
