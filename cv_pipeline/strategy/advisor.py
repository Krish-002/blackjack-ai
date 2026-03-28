"""Action advisor combining deviations, basic strategy, and bet spread."""

from typing import Dict

from common.card import Card
from common.hand import Hand
from common.strategy_tables import HARD_STRATEGY, ILLUSTRIOUS_18, PAIR_STRATEGY, SOFT_STRATEGY
from cv_pipeline.strategy.ev_calculator import kelly_units


def _dealer_value(dealer_upcard: Card) -> int:
    if dealer_upcard.rank == "A":
        return 1
    if dealer_upcard.rank in {"10", "J", "Q", "K"}:
        return 10
    return int(dealer_upcard.rank)


def suggest(player_hand: Hand, dealer_upcard: Card, true_count: float, can_double: bool, can_split: bool) -> Dict[str, object]:
    """Recommend blackjack action and bet size.

    Args:
        player_hand: Player hand state.
        dealer_upcard: Dealer exposed upcard.
        true_count: True count value.
        can_double: Whether double is legal.
        can_split: Whether split is legal.

    Returns:
        Dict with action, bet_units, and reasoning.
    """
    dealer_val = _dealer_value(dealer_upcard)
    total = player_hand.total()

    hand_type = "soft" if player_hand.is_soft() else "hard"
    deviation_key = (hand_type, total, dealer_val)
    if deviation_key in ILLUSTRIOUS_18:
        threshold, action = ILLUSTRIOUS_18[deviation_key]
        if true_count >= threshold:
            return {"action": action, "bet_units": kelly_units(true_count), "reasoning": "Illustrious 18 deviation"}

    if can_split and player_hand.is_pair():
        pair_rank = 8 if player_hand.cards[0].rank in {"8"} else 9 if player_hand.cards[0].rank in {"9"} else None
        if pair_rank is not None:
            action = PAIR_STRATEGY.get((pair_rank, dealer_val), "HIT")
            return {"action": action, "bet_units": kelly_units(true_count), "reasoning": "Pair strategy"}

    table = SOFT_STRATEGY if player_hand.is_soft() else HARD_STRATEGY
    action = table.get((total, dealer_val), "HIT")
    if action == "DOUBLE" and not can_double:
        action = "HIT"
    return {"action": action, "bet_units": kelly_units(true_count), "reasoning": "Basic strategy"}
