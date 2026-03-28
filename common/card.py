"""Card domain model and Hi-Lo mapping utilities."""

from dataclasses import dataclass


@dataclass
class Card:
    """Represents one detected or simulated playing card.

    Args:
        rank: Card rank (e.g., "2", "10", "J", "A").
        suit: Card suit ("c", "d", "h", "s").
        hi_lo_value: Hi-Lo counting value for this rank.
        is_counted: Whether this card has already affected running count.
    """

    rank: str
    suit: str
    hi_lo_value: int
    is_counted: bool = False

    @property
    def label(self) -> str:
        """Return compact card label.

        Returns:
            Rank+suit label such as "Kh" or "7d".
        """
        return f"{self.rank}{self.suit}"
