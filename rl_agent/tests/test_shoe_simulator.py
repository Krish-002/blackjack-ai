"""Tests for shoe composition and reshuffle behavior."""

from rl_agent.environment.shoe_simulator import ShoeSimulator


def test_shoe_size() -> None:
    shoe = ShoeSimulator(num_decks=6)
    assert len(shoe.cards) == 312


def test_draw_reduces_size() -> None:
    shoe = ShoeSimulator(num_decks=1)
    before = len(shoe.cards)
    _ = shoe.draw()
    assert len(shoe.cards) == before - 1


def test_true_count_is_float() -> None:
    shoe = ShoeSimulator(num_decks=1)
    _ = shoe.draw()
    assert isinstance(shoe.true_count, float)
