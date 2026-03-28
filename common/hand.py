"""Hand domain model with blackjack-oriented helper methods."""

from dataclasses import dataclass, field
from typing import List

from common.card import Card


@dataclass
class Hand:
    """Container for cards and blackjack value helpers.

    Args:
        cards: Cards currently belonging to this hand.
    """

    cards: List[Card] = field(default_factory=list)

    def total(self) -> int:
        """Compute blackjack total with soft-ace handling.

        Returns:
            Best legal hand total, or minimum bust total if all bust.
        """
        total = 0
        aces = 0
        for card in self.cards:
            if card.rank == "A":
                total += 11
                aces += 1
            elif card.rank in {"K", "Q", "J", "10"}:
                total += 10
            else:
                total += int(card.rank)
        while total > 21 and aces > 0:
            total -= 10
            aces -= 1
        return total

    def is_soft(self) -> bool:
        """Check whether the hand is soft.

        Returns:
            True when at least one ace counts as 11 in the current total.
        """
        base = 0
        aces = 0
        for card in self.cards:
            if card.rank == "A":
                aces += 1
                base += 1
            elif card.rank in {"K", "Q", "J", "10"}:
                base += 10
            else:
                base += int(card.rank)
        return aces > 0 and (base + 10) <= 21

    def is_pair(self) -> bool:
        """Check pair eligibility for splits.

        Returns:
            True when exactly two cards share rank value.
        """
        if len(self.cards) != 2:
            return False
        return self.cards[0].rank == self.cards[1].rank
