"""Frame-level orchestration across CV and strategy modules."""

from typing import Tuple

import numpy as np

from common.card import Card
from common.hand import Hand
from cv_pipeline.detection.inference import CardDetector
from cv_pipeline.detection.perspective import warp
from cv_pipeline.detection.tracker import CardTracker
from cv_pipeline.strategy import advisor, fsm
from cv_pipeline.strategy.counter import HiLoCounter
from cv_pipeline.ui.overlay import draw


def process_frame(
    frame: np.ndarray,
    state: fsm.GameState,
    detector: CardDetector,
    tracker: CardTracker,
    counter: HiLoCounter,
) -> Tuple[np.ndarray, fsm.GameState]:
    """Process one frame and annotate strategy outputs.

    Args:
        frame: Raw input frame.
        state: Existing game state.
        detector: Card detector instance.
        tracker: Card tracker instance.
        counter: Hi-Lo counter.

    Returns:
        Tuple of annotated frame and updated state.
    """
    warped = warp(frame)
    detections = detector.detect(warped)
    tracked = tracker.update(detections)
    state = fsm.update(state, tracked, frame_height=warped.shape[0])

    for det in tracked:
        label = det.get("label", "")
        if len(label) >= 2:
            rank, suit = label[:-1], label[-1]
            value = 1 if rank in {"2", "3", "4", "5", "6"} else -1 if rank in {"10", "J", "Q", "K", "A"} else 0
            counter.observe(Card(rank=rank, suit=suit, hi_lo_value=value))

    player_cards = [Card(rank=d["label"][:-1], suit=d["label"][-1], hi_lo_value=0) for d in state.player_hands.get("main", []) if d.get("label")]
    dealer_card = Card(rank="10", suit="s", hi_lo_value=-1)
    rec = advisor.suggest(Hand(player_cards), dealer_card, counter.true_count, can_double=True, can_split=True)
    annotated = draw(warped, tracked, counter.running_count, counter.true_count, str(rec["action"]), int(rec["bet_units"]))
    return annotated, state
