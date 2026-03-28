"""Training entrypoint for YOLOv8 card detector fine-tuning."""

import argparse
from pathlib import Path


def train(config_path: Path) -> Path:
    """Run fine-tuning and return best checkpoint path.

    Args:
        config_path: Path to CV config YAML.

    Returns:
        Path to expected best checkpoint.
    """
    # Placeholder for Ultralytics training flow:
    # YOLO('yolov8n.pt').train(epochs=100, patience=15, ...)
    best = Path("cv_pipeline/detection/weights/best.pt")
    best.parent.mkdir(parents=True, exist_ok=True)
    return best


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
    print(f"Best model placeholder at: {path}")
