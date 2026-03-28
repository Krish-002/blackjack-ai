"""Finite-state game flow and card zone assignment logic."""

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
    """High-level round state and zone groupings."""

    phase: Phase = Phase.WAITING
    dealer_cards: List[dict] = field(default_factory=list)
    player_hands: Dict[str, List[dict]] = field(default_factory=lambda: {"main": []})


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


def update(state: GameState, tracked_cards: List[dict], frame_height: int) -> GameState:
    """Advance game state machine and repartition zones.

    Args:
        state: Previous game state.
        tracked_cards: Tracked card dictionaries.
        frame_height: Frame height.

    Returns:
        Updated game state.
    """
    dealer = [c for c in tracked_cards if assign_zone(c["bbox"], frame_height) == "DEALER_ZONE"]
    player = [c for c in tracked_cards if assign_zone(c["bbox"], frame_height) == "PLAYER_ZONE"]

    state.dealer_cards = dealer
    state.player_hands["main"] = player

    if state.phase == Phase.WAITING and tracked_cards:
        state.phase = Phase.DEALING
    elif state.phase == Phase.DEALING and len(player) >= 2:
        state.phase = Phase.PLAYER_TURN
    elif state.phase == Phase.PLAYER_TURN and len(dealer) >= 2:
        state.phase = Phase.DEALER_TURN
    elif state.phase == Phase.DEALER_TURN:
        state.phase = Phase.PAYOUT
    elif state.phase == Phase.PAYOUT and not tracked_cards:
        state.phase = Phase.WAITING

    return state
