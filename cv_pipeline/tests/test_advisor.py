"""Unit tests for strategy advisor lookup flow."""

from common.card import Card
from common.hand import Hand
from cv_pipeline.strategy.advisor import bet_units_from_true_count, suggest


def test_illustrious_deviation_takes_priority() -> None:
    hand = Hand(cards=[Card("10", "h", -1), Card("6", "d", 1)])
    dealer = Card("10", "s", -1)
    rec = suggest(hand, dealer, true_count=1.0, can_double=True, can_split=False)
    assert rec["action"] == "STAND"
    assert "Illustrious" in str(rec["reasoning"])


def test_basic_strategy_fallback() -> None:
    hand = Hand(cards=[Card("10", "h", -1), Card("2", "d", 1)])
    dealer = Card("4", "s", 1)
    rec = suggest(hand, dealer, true_count=-1.0, can_double=True, can_split=False)
    assert rec["action"] == "STAND"


def test_bet_mapping() -> None:
    assert bet_units_from_true_count(0.0) == 1
    assert bet_units_from_true_count(2.0) == 2
    assert bet_units_from_true_count(3.2) == 4
    assert bet_units_from_true_count(5.0) == 6
