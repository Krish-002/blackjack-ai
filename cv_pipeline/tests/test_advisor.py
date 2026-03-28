"""Unit tests for strategy advisor lookup flow."""

from common.card import Card
from common.hand import Hand
from cv_pipeline.strategy.advisor import suggest


def test_illustrious_deviation_takes_priority() -> None:
    hand = Hand(cards=[Card("10", "h", -1), Card("6", "d", 1)])
    dealer = Card("10", "s", -1)
    rec = suggest(hand, dealer, true_count=1.0, can_double=True, can_split=False)
    assert rec["action"] == "STAND"


def test_basic_strategy_fallback() -> None:
    hand = Hand(cards=[Card("10", "h", -1), Card("2", "d", 1)])
    dealer = Card("4", "s", 1)
    rec = suggest(hand, dealer, true_count=0.0, can_double=True, can_split=False)
    assert rec["action"] == "STAND"
