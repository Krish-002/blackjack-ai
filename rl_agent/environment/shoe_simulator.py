"""Multi-deck shoe simulator with penetration-based reshuffle."""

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

    def __post_init__(self) -> None:
        self.reset_shoe()

    def reset_shoe(self) -> None:
        """Rebuild and shuffle shoe.

        Returns:
            None.
        """
        ranks = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]
        suits = ["c", "d", "h", "s"]
        hi_lo = {**{str(v): 1 for v in range(2, 7)}, **{str(v): 0 for v in range(7, 10)}, "10": -1, "J": -1, "Q": -1, "K": -1, "A": -1}
        self.cards = [Card(rank=r, suit=s, hi_lo_value=hi_lo[r]) for _ in range(self.num_decks) for s in suits for r in ranks]
        random.shuffle(self.cards)

    def draw(self) -> Card:
        """Draw one card and reshuffle near cut card.

        Returns:
            Drawn card.
        """
        consumed_ratio = 1.0 - (len(self.cards) / (self.num_decks * 52))
        if consumed_ratio >= self.reshuffle_penetration or not self.cards:
            self.reset_shoe()
        return self.cards.pop()
