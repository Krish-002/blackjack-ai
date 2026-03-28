"""Shoe state helpers shared by counting and recommendation logic."""

from dataclasses import dataclass


@dataclass
class ShoeState:
    """Tracks shoe depletion statistics.

    Args:
        decks_total: Number of decks in the shoe.
        cards_seen: Number of exposed cards in current shoe.
    """

    decks_total: int = 6
    cards_seen: int = 0

    @property
    def decks_remaining(self) -> float:
        """Estimate decks remaining in the shoe.

        Returns:
            Remaining deck estimate, lower bounded by 0.25.
        """
        remaining_cards = max((self.decks_total * 52) - self.cards_seen, 13)
        return remaining_cards / 52.0
