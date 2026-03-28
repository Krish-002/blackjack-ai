"""Frame-level orchestration across CV and strategy modules."""

from __future__ import annotations

from typing import Mapping, Tuple

import numpy as np

from common.card import Card
from common.hand import Hand
from cv_pipeline.detection.inference import CardDetector
from cv_pipeline.detection.perspective import warp
from cv_pipeline.detection.tracker import CardTracker
from cv_pipeline.strategy import advisor, fsm
from cv_pipeline.strategy.counter import HiLoCounter
from cv_pipeline.ui.overlay import draw


def _card_from_label(label: str) -> Card | None:
    if not label or len(label) < 2:
        return None
    rank = label[:-1]
    suit = label[-1]
    if rank in {"2", "3", "4", "5", "6"}:
        hi_lo = 1
    elif rank in {"10", "J", "Q", "K", "A"}:
        hi_lo = -1
    else:
        hi_lo = 0
    return Card(rank=rank, suit=suit, hi_lo_value=hi_lo)


def process_frame(
    frame: np.ndarray,
    state: fsm.GameState,
    detector: CardDetector,
    tracker: CardTracker,
    counter: HiLoCounter,
    zone_split_ratio: float = 0.4,
    bet_spread: Mapping[str, int] | None = None,
) -> Tuple[np.ndarray, fsm.GameState]:
    """Process one frame and annotate strategy outputs.

    Args:
        frame: Raw input frame.
        state: Existing game state.
        detector: Card detector instance.
        tracker: Card tracker instance.
        counter: Hi-Lo counter.
        zone_split_ratio: Ratio delimiting dealer vs player zone.
        bet_spread: Optional betting spread config.

    Returns:
        Tuple of annotated frame and updated state.
    """
    warped = warp(frame)
    detections = detector.detect(warped)
    tracked = tracker.update(detections)
    state = fsm.update(state, tracked, frame_height=warped.shape[0], dealer_split_ratio=zone_split_ratio)

    for det in tracked:
        track_id = int(det.get("track_id", -1))
        if track_id in state.counted_track_ids:
            continue
        card = _card_from_label(det.get("label", ""))
        if card is None:
            continue
        counter.observe(card)
        state.counted_track_ids.add(track_id)

    player_cards = []
    if "left" in state.player_hands or "right" in state.player_hands:
        active_hand = state.player_hands.get("left", [])
    else:
        active_hand = state.player_hands.get("main", [])

    for det in active_hand:
        card = _card_from_label(det.get("label", ""))
        if card is not None:
            player_cards.append(card)

    dealer_card = _card_from_label(state.dealer_cards[0].get("label", "")) if state.dealer_cards else Card("10", "s", -1)
    recommendation = advisor.suggest(
        Hand(player_cards),
        dealer_card if dealer_card is not None else Card("10", "s", -1),
        counter.true_count,
        can_double=len(player_cards) == 2,
        can_split=len(player_cards) == 2,
        bet_spread=bet_spread,
    )

    annotated = draw(
        warped,
        tracked,
        counter.running_count,
        counter.true_count,
        str(recommendation["action"]),
        int(recommendation["bet_units"]),
    )
    return annotated, state
