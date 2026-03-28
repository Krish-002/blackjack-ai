"""Dealer policy utilities for deterministic blackjack rules."""

from common.hand import Hand


def should_hit(hand: Hand) -> bool:
    """Determine whether dealer must hit.

    Args:
        hand: Dealer hand.

    Returns:
        True when dealer should take another card.
    """
    total = hand.total()
    return total < 17 or (total == 17 and hand.is_soft())
