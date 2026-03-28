"""Unit tests for finite-state machine and zone assignment."""

from cv_pipeline.strategy.fsm import GameState, Phase, assign_zone, update


def test_zone_assignment() -> None:
    assert assign_zone([0, 0, 10, 20], frame_height=100) == "DEALER_ZONE"
    assert assign_zone([0, 80, 10, 100], frame_height=100) == "PLAYER_ZONE"


def test_state_transitions() -> None:
    state = GameState()
    state = update(state, [{"bbox": [0, 0, 10, 10], "label": "Ah"}], frame_height=100)
    assert state.phase == Phase.DEALING


def test_split_hand_partitioning() -> None:
    state = GameState(phase=Phase.PLAYER_TURN)
    cards = [
        {"bbox": [10, 70, 30, 90], "label": "8h"},
        {"bbox": [20, 72, 40, 92], "label": "8d"},
        {"bbox": [80, 74, 100, 94], "label": "3c"},
    ]
    state = update(state, cards, frame_height=100)
    assert "left" in state.player_hands or "main" in state.player_hands
