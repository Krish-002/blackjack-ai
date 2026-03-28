"""Action advisor combining deviations, basic strategy, and configurable bet spread."""

from __future__ import annotations

from typing import Dict, Mapping

from common.card import Card
from common.hand import Hand
from common.strategy_tables import HARD_STRATEGY, ILLUSTRIOUS_18, PAIR_STRATEGY, SOFT_STRATEGY, pair_rank_value


DEFAULT_BET_SPREAD = {"<=1": 1, "2": 2, "3": 4, ">=4": 6}


def _dealer_value(dealer_upcard: Card) -> int:
    """Convert dealer upcard rank to strategy table integer."""
    if dealer_upcard.rank == "A":
        return 1
    if dealer_upcard.rank in {"10", "J", "Q", "K"}:
        return 10
    return int(dealer_upcard.rank)


def bet_units_from_true_count(true_count: float, bet_spread: Mapping[str, int] | None = None) -> int:
    """Map true count to integer betting units.

    Args:
        true_count: Current true count.
        bet_spread: Optional mapping from config.

    Returns:
        Integer betting units.
    """
    spread = dict(DEFAULT_BET_SPREAD if bet_spread is None else bet_spread)
    if true_count <= 1:
        return int(spread.get("<=1", 1))
    if 1 < true_count < 3:
        return int(spread.get("2", 2))
    if 3 <= true_count < 4:
        return int(spread.get("3", 4))
    return int(spread.get(">=4", 6))


def suggest(
    player_hand: Hand,
    dealer_upcard: Card,
    true_count: float,
    can_double: bool,
    can_split: bool,
    bet_spread: Mapping[str, int] | None = None,
) -> Dict[str, object]:
    """Recommend blackjack action and bet size.

    Args:
        player_hand: Player hand state.
        dealer_upcard: Dealer exposed upcard.
        true_count: True count value.
        can_double: Whether double is legal.
        can_split: Whether split is legal.
        bet_spread: Optional mapping from `cv_pipeline/config.yaml`.

    Returns:
        Dict with action, bet_units, and reasoning.
    """
    dealer_val = _dealer_value(dealer_upcard)
    total = player_hand.total()
    hand_type = "soft" if player_hand.is_soft() else "hard"

    if can_split and player_hand.is_pair():
        pair_value = pair_rank_value(player_hand.cards[0].rank)
        deviation_key = ("pair", pair_value * 2, dealer_val)
        if deviation_key in ILLUSTRIOUS_18:
            threshold, action = ILLUSTRIOUS_18[deviation_key]
            if true_count >= threshold:
                return {
                    "action": action,
                    "bet_units": bet_units_from_true_count(true_count, bet_spread),
                    "reasoning": f"Illustrious 18 pair deviation @ TC>={threshold}",
                }

    deviation_key = (hand_type, total, dealer_val)
    if deviation_key in ILLUSTRIOUS_18:
        threshold, action = ILLUSTRIOUS_18[deviation_key]
        if true_count >= threshold:
            if action == "DOUBLE" and not can_double:
                action = "HIT"
            return {
                "action": action,
                "bet_units": bet_units_from_true_count(true_count, bet_spread),
                "reasoning": f"Illustrious 18 deviation @ TC>={threshold}",
            }

    if can_split and player_hand.is_pair():
        pair_value = pair_rank_value(player_hand.cards[0].rank)
        action = PAIR_STRATEGY.get((pair_value, dealer_val), "HIT")
        if action == "DOUBLE" and not can_double:
            action = "HIT"
        return {
            "action": action,
            "bet_units": bet_units_from_true_count(true_count, bet_spread),
            "reasoning": "Basic pair strategy",
        }

    table = SOFT_STRATEGY if player_hand.is_soft() else HARD_STRATEGY
    action = table.get((total, dealer_val), "HIT")
    if action == "DOUBLE" and not can_double:
        action = "HIT"
    return {
        "action": action,
        "bet_units": bet_units_from_true_count(true_count, bet_spread),
        "reasoning": "Basic strategy",
    }
