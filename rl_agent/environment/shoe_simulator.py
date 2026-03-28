"""Multi-deck shoe simulator with penetration-based reshuffle and Hi-Lo tracking."""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import List

from common.card import Card


@dataclass
class ShoeSimulator:
    """Simulates a multi-deck blackjack shoe.

    Args:
        num_decks: Number of standard 52-card decks.
        reshuffle_penetration: Fraction of cards consumed before reshuffling.
    """

    num_decks: int = 6
    reshuffle_penetration: float = 0.75
    cards: List[Card] = field(default_factory=list)
    running_count: int = 0

    def __post_init__(self) -> None:
        self.reset_shoe()

    @property
    def decks_remaining(self) -> float:
        """Estimate decks remaining in shoe."""
        return max(len(self.cards) / 52.0, 0.25)

    @property
    def true_count(self) -> float:
        """Current true count rounded to nearest half-deck."""
        return round((self.running_count / self.decks_remaining) * 2) / 2.0

    def reset_shoe(self) -> None:
        """Rebuild and shuffle shoe.

        Returns:
            None.
        """
        ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
        suits = ["c", "d", "h", "s"]
        hi_lo = {
            **{str(v): 1 for v in range(2, 7)},
            **{str(v): 0 for v in range(7, 10)},
            "10": -1,
            "J": -1,
            "Q": -1,
            "K": -1,
            "A": -1,
        }
        self.cards = [Card(rank=r, suit=s, hi_lo_value=hi_lo[r]) for _ in range(self.num_decks) for s in suits for r in ranks]
        random.shuffle(self.cards)
        self.running_count = 0

    def draw(self) -> Card:
        """Draw one card and reshuffle near cut card.

        Returns:
            Drawn card.
        """
        consumed_ratio = 1.0 - (len(self.cards) / (self.num_decks * 52))
        if consumed_ratio >= self.reshuffle_penetration or not self.cards:
            self.reset_shoe()

        card = self.cards.pop()
        self.running_count += card.hi_lo_value
        return card
