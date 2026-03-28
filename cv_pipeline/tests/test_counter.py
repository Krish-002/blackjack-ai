"""Unit tests for Hi-Lo counter behavior."""

from common.card import Card
from cv_pipeline.strategy.counter import HiLoCounter
from cv_pipeline.strategy.shoe import ShoeState


def test_running_and_true_count_rounding() -> None:
    counter = HiLoCounter(shoe=ShoeState(decks_total=6))
    for rank, value in [("2", 1), ("5", 1), ("K", -1)]:
        counter.observe(Card(rank=rank, suit="h", hi_lo_value=value))
    assert counter.running_count == 1
    assert isinstance(counter.true_count, float)


def test_count_once_only() -> None:
    counter = HiLoCounter(shoe=ShoeState())
    card = Card(rank="A", suit="s", hi_lo_value=-1)
    counter.observe(card)
    counter.observe(card)
    assert counter.running_count == -1
