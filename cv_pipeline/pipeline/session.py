"""CLI runtime for processing video files and writing annotated output."""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import yaml

from cv_pipeline.detection.inference import CardDetector
from cv_pipeline.detection.tracker import CardTracker
from cv_pipeline.pipeline.frame_processor import process_frame
from cv_pipeline.strategy.counter import HiLoCounter
from cv_pipeline.strategy.fsm import GameState
from cv_pipeline.strategy.shoe import ShoeState


def run_session(source: Path, config_path: Path) -> Path:
    """Run full video pipeline over an input video file.

    Args:
        source: Input video file path.
        config_path: Pipeline config path.

    Returns:
        Output video path.
    """
    cfg = yaml.safe_load(config_path.read_text())
    cap = cv2.VideoCapture(str(source))
    if not cap.isOpened():
        raise FileNotFoundError(f"Unable to open video source: {source}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    output_path = Path("cv_pipeline/output/annotated_output.mp4")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    writer = cv2.VideoWriter(str(output_path), cv2.VideoWriter_fourcc(*"mp4v"), fps, (width, height))

    detector = CardDetector(cfg.get("model_path", ""))
    detector.load()
    tracker_cfg = cfg.get("tracker", {})
    tracker = CardTracker(
        max_missing_frames=int(tracker_cfg.get("max_missing_frames", 10)),
        assignment_distance=float(tracker_cfg.get("assignment_distance", 40.0)),
    )
    counter = HiLoCounter(shoe=ShoeState())
    state = GameState()

    zone_split_ratio = float(cfg.get("zone_split_ratio", 0.4))
    bet_spread = cfg.get("bet_spread", None)

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        annotated, state = process_frame(
            frame,
            state,
            detector,
            tracker,
            counter,
            zone_split_ratio=zone_split_ratio,
            bet_spread=bet_spread,
        )
        writer.write(annotated)

    writer.release()
    cap.release()
    return output_path


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed namespace.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    out = run_session(args.source, args.config)
    print(f"Wrote annotated video to {out}")
