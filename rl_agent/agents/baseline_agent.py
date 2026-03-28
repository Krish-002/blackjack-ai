"""Deterministic basic-strategy benchmark policy."""

from common.card import Card
from common.hand import Hand
from common.strategy_tables import HARD_STRATEGY, PAIR_STRATEGY, SOFT_STRATEGY


class BasicStrategyBaseline:
    """Baseline policy that applies fixed strategy tables."""

    def act(self, player_hand: Hand, dealer_upcard: Card, can_double: bool, can_split: bool) -> int:
        """Select action index: 0=Stand,1=Hit,2=Double,3=Split.

        Args:
            player_hand: Player hand.
            dealer_upcard: Dealer upcard.
            can_double: Whether double is legal.
            can_split: Whether split is legal.

        Returns:
            Action index.
        """
        dealer_val = 1 if dealer_upcard.rank == "A" else 10 if dealer_upcard.rank in {"10", "J", "Q", "K"} else int(dealer_upcard.rank)
        if can_split and player_hand.is_pair() and player_hand.cards[0].rank == "8":
            action = PAIR_STRATEGY.get((8, dealer_val), "HIT")
        else:
            table = SOFT_STRATEGY if player_hand.is_soft() else HARD_STRATEGY
            action = table.get((player_hand.total(), dealer_val), "HIT")
        if action == "DOUBLE" and not can_double:
            action = "HIT"
        mapping = {"STAND": 0, "HIT": 1, "DOUBLE": 2, "SPLIT": 3}
        return mapping.get(action, 1)
