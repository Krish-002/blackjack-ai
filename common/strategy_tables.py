"""Basic strategy and Illustrious 18 deviation lookup tables."""

from typing import Dict, Tuple

# Key format: (player_total, dealer_upcard)
HARD_STRATEGY: Dict[Tuple[int, int], str] = {(16, 10): "HIT", (12, 4): "STAND", (11, 6): "DOUBLE"}
SOFT_STRATEGY: Dict[Tuple[int, int], str] = {(18, 9): "HIT", (18, 6): "DOUBLE"}
PAIR_STRATEGY: Dict[Tuple[int, int], str] = {(8, 10): "SPLIT", (9, 7): "STAND"}

# Key format: (hand_type, player_total, dealer_upcard) -> (index, action_if_at_or_above)
ILLUSTRIOUS_18: Dict[Tuple[str, int, int], Tuple[float, str]] = {
    ("hard", 16, 10): (0.0, "STAND"),
    ("hard", 15, 10): (4.0, "STAND"),
    ("hard", 12, 3): (2.0, "STAND"),
}
