"""Basic strategy and Illustrious 18 deviation tables for blackjack decisions."""

from __future__ import annotations

from typing import Dict, Tuple

# Dealer columns use 1 for Ace and 2-10 for pip/ten value cards.
DEALER_UPCARDS = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10)

# Hard totals strategy (H17, DAS, late surrender not modeled).
# Actions: HIT, STAND, DOUBLE
HARD_STRATEGY: Dict[Tuple[int, int], str] = {}
for d in DEALER_UPCARDS:
    for total in range(4, 22):
        HARD_STRATEGY[(total, d)] = "HIT"

for d in DEALER_UPCARDS:
    HARD_STRATEGY[(17, d)] = "STAND"
    HARD_STRATEGY[(18, d)] = "STAND"
    HARD_STRATEGY[(19, d)] = "STAND"
    HARD_STRATEGY[(20, d)] = "STAND"
    HARD_STRATEGY[(21, d)] = "STAND"

for d in (4, 5, 6):
    HARD_STRATEGY[(12, d)] = "STAND"
for total in (13, 14, 15, 16):
    for d in (2, 3, 4, 5, 6):
        HARD_STRATEGY[(total, d)] = "STAND"

for d in (3, 4, 5, 6):
    HARD_STRATEGY[(9, d)] = "DOUBLE"
for d in (2, 3, 4, 5, 6, 7, 8, 9):
    HARD_STRATEGY[(10, d)] = "DOUBLE"
for d in DEALER_UPCARDS:
    HARD_STRATEGY[(11, d)] = "DOUBLE"

# Soft totals (A,2 to A,9 represented as totals 13..20)
SOFT_STRATEGY: Dict[Tuple[int, int], str] = {}
for d in DEALER_UPCARDS:
    for total in range(13, 21):
        SOFT_STRATEGY[(total, d)] = "HIT"

for total in (19, 20):
    for d in DEALER_UPCARDS:
        SOFT_STRATEGY[(total, d)] = "STAND"

for d in (5, 6):
    SOFT_STRATEGY[(13, d)] = "DOUBLE"
    SOFT_STRATEGY[(14, d)] = "DOUBLE"
for d in (4, 5, 6):
    SOFT_STRATEGY[(15, d)] = "DOUBLE"
    SOFT_STRATEGY[(16, d)] = "DOUBLE"
for d in (3, 4, 5, 6):
    SOFT_STRATEGY[(17, d)] = "DOUBLE"
for d in (2, 3, 4, 5, 6):
    SOFT_STRATEGY[(18, d)] = "DOUBLE"
for d in (2, 7, 8):
    SOFT_STRATEGY[(18, d)] = "STAND"

# Pair strategy keyed by pair value (1 for AA, 10 for TT/JJ/QQ/KK, 2..9 otherwise)
PAIR_STRATEGY: Dict[Tuple[int, int], str] = {}
for d in DEALER_UPCARDS:
    PAIR_STRATEGY[(1, d)] = "SPLIT"
    PAIR_STRATEGY[(8, d)] = "SPLIT"
    PAIR_STRATEGY[(10, d)] = "STAND"

for d in (2, 3, 4, 5, 6, 7):
    PAIR_STRATEGY[(2, d)] = "SPLIT"
    PAIR_STRATEGY[(3, d)] = "SPLIT"
for d in DEALER_UPCARDS:
    PAIR_STRATEGY.setdefault((2, d), "HIT")
    PAIR_STRATEGY.setdefault((3, d), "HIT")

for d in (5, 6):
    PAIR_STRATEGY[(4, d)] = "SPLIT"
for d in DEALER_UPCARDS:
    PAIR_STRATEGY.setdefault((4, d), "HIT")

for d in DEALER_UPCARDS:
    PAIR_STRATEGY[(5, d)] = HARD_STRATEGY[(10, d)]

for d in (2, 3, 4, 5, 6):
    PAIR_STRATEGY[(6, d)] = "SPLIT"
for d in DEALER_UPCARDS:
    PAIR_STRATEGY.setdefault((6, d), "HIT")

for d in (2, 3, 4, 5, 6, 7):
    PAIR_STRATEGY[(7, d)] = "SPLIT"
for d in DEALER_UPCARDS:
    PAIR_STRATEGY.setdefault((7, d), "HIT")

for d in (2, 3, 4, 5, 6, 8, 9):
    PAIR_STRATEGY[(9, d)] = "SPLIT"
PAIR_STRATEGY[(9, 7)] = "STAND"
PAIR_STRATEGY[(9, 10)] = "STAND"
PAIR_STRATEGY[(9, 1)] = "STAND"

# Illustrious 18: (hand_type, player_total, dealer_upcard) -> (true_count_threshold, take_action)
ILLUSTRIOUS_18: Dict[Tuple[str, int, int], Tuple[float, str]] = {
    ("hard", 16, 10): (0.0, "STAND"),
    ("hard", 15, 10): (4.0, "STAND"),
    ("hard", 10, 10): (4.0, "DOUBLE"),
    ("hard", 12, 3): (2.0, "STAND"),
    ("hard", 12, 2): (3.0, "STAND"),
    ("hard", 11, 1): (1.0, "DOUBLE"),
    ("hard", 9, 2): (1.0, "DOUBLE"),
    ("hard", 10, 1): (4.0, "DOUBLE"),
    ("hard", 9, 7): (3.0, "DOUBLE"),
    ("hard", 16, 9): (5.0, "STAND"),
    ("hard", 13, 2): (-1.0, "STAND"),
    ("hard", 12, 4): (0.0, "STAND"),
    ("hard", 12, 5): (-2.0, "STAND"),
    ("hard", 12, 6): (-1.0, "STAND"),
    ("hard", 13, 3): (-2.0, "STAND"),
    ("hard", 15, 9): (2.0, "STAND"),
    ("hard", 15, 1): (5.0, "STAND"),
    ("pair", 20, 5): (5.0, "SPLIT"),
}


def pair_rank_value(rank: str) -> int:
    """Convert a rank string into pair strategy lookup value.

    Args:
        rank: Card rank string.

    Returns:
        Normalized pair rank value.
    """
    if rank == "A":
        return 1
    if rank in {"10", "J", "Q", "K"}:
        return 10
    return int(rank)
