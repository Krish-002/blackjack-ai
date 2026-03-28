"""Finite-state game flow and card zone assignment logic for blackjack rounds."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class Phase(str, Enum):
    """Blackjack round phases."""

    WAITING = "WAITING"
    DEALING = "DEALING"
    PLAYER_TURN = "PLAYER_TURN"
    DEALER_TURN = "DEALER_TURN"
    PAYOUT = "PAYOUT"


@dataclass
class GameState:
    """High-level round state and zone groupings.

    Args:
        phase: Current round phase.
        dealer_cards: Current dealer-zone cards.
        player_hands: Mapping of hand key to card detections.
    """

    phase: Phase = Phase.WAITING
    dealer_cards: List[dict] = field(default_factory=list)
    player_hands: Dict[str, List[dict]] = field(default_factory=lambda: {"main": []})
    counted_track_ids: set[int] = field(default_factory=set)



def assign_zone(bbox: List[float], frame_height: int, dealer_split_ratio: float = 0.4) -> str:
    """Assign card to dealer/player zone based on y-position.

    Args:
        bbox: [x1, y1, x2, y2].
        frame_height: Frame height in pixels.
        dealer_split_ratio: Top-frame ratio mapped to dealer.

    Returns:
        Zone label string.
    """
    _, y1, _, y2 = bbox
    center_y = (y1 + y2) / 2
    return "DEALER_ZONE" if center_y <= frame_height * dealer_split_ratio else "PLAYER_ZONE"


def _split_player_hands(cards: List[dict]) -> Dict[str, List[dict]]:
    """Split player cards into one or two hands by horizontal location.

    Args:
        cards: Player-zone tracked cards.

    Returns:
        Dict with either only `main`, or `left`/`right` keys.
    """
    if len(cards) < 2:
        return {"main": cards}

    sorted_cards = sorted(cards, key=lambda c: (c["bbox"][0] + c["bbox"][2]) / 2)
    first_two = sorted_cards[:2]
    pair_like = len(first_two) == 2 and first_two[0].get("label", "")[:-1] == first_two[1].get("label", "")[:-1]
    if not pair_like:
        return {"main": sorted_cards}

    centers = [((c["bbox"][0] + c["bbox"][2]) / 2) for c in sorted_cards]
    pivot = sum(centers) / len(centers)
    left = [c for c in sorted_cards if ((c["bbox"][0] + c["bbox"][2]) / 2) <= pivot]
    right = [c for c in sorted_cards if ((c["bbox"][0] + c["bbox"][2]) / 2) > pivot]
    if left and right:
        return {"left": left, "right": right}
    return {"main": sorted_cards}


def update(state: GameState, tracked_cards: List[dict], frame_height: int, dealer_split_ratio: float = 0.4) -> GameState:
    """Advance game state machine and repartition zones.

    Args:
        state: Previous game state.
        tracked_cards: Tracked card dictionaries.
        frame_height: Frame height.
        dealer_split_ratio: Zone ratio for dealer area.

    Returns:
        Updated game state.
    """
    dealer = [
        c
        for c in tracked_cards
        if assign_zone(c["bbox"], frame_height, dealer_split_ratio=dealer_split_ratio) == "DEALER_ZONE"
    ]
    player = [
        c
        for c in tracked_cards
        if assign_zone(c["bbox"], frame_height, dealer_split_ratio=dealer_split_ratio) == "PLAYER_ZONE"
    ]

    state.dealer_cards = dealer
    state.player_hands = _split_player_hands(player)
    player_count = sum(len(v) for v in state.player_hands.values())

    if state.phase == Phase.WAITING and tracked_cards:
        state.phase = Phase.DEALING
    elif state.phase == Phase.DEALING and player_count >= 2:
        state.phase = Phase.PLAYER_TURN
    elif state.phase == Phase.PLAYER_TURN and len(dealer) >= 2:
        state.phase = Phase.DEALER_TURN
    elif state.phase == Phase.DEALER_TURN:
        state.phase = Phase.PAYOUT
    elif state.phase == Phase.PAYOUT and not tracked_cards:
        state.phase = Phase.WAITING

    return state
