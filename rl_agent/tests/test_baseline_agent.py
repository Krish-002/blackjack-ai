"""Tests for deterministic baseline strategy decisions."""

from common.card import Card
from common.hand import Hand
from rl_agent.agents.baseline_agent import BasicStrategyBaseline


def test_baseline_pair_split_eights() -> None:
    agent = BasicStrategyBaseline()
    hand = Hand([Card("8", "h", 1), Card("8", "d", 1)])
    action = agent.act(hand, Card("10", "s", -1), can_double=True, can_split=True)
    assert action == 3
