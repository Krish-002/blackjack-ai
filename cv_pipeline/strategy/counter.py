"""Hi-Lo running and true count engine."""

from dataclasses import dataclass

from common.card import Card
from cv_pipeline.strategy.shoe import ShoeState


@dataclass
class HiLoCounter:
    """Maintains running and true counts for blackjack advantage play."""

    shoe: ShoeState
    running_count: int = 0

    def observe(self, card: Card) -> None:
        """Count a card once.

        Args:
            card: Observed card.

        Returns:
            None.
        """
        if card.is_counted:
            return
        self.running_count += card.hi_lo_value
        card.is_counted = True
        self.shoe.cards_seen += 1

    @property
    def true_count(self) -> float:
        """Compute true count rounded to nearest 0.5.

        Returns:
            Rounded true count.
        """
        raw = self.running_count / self.shoe.decks_remaining
        return round(raw * 2) / 2.0

    def reset(self) -> None:
        """Reset counter and shoe to new-shoe state.

        Returns:
            None.
        """
        self.running_count = 0
        self.shoe.cards_seen = 0
