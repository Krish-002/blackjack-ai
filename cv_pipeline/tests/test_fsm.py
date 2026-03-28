"""Unit tests for finite-state machine and zone assignment."""

from cv_pipeline.strategy.fsm import GameState, Phase, assign_zone, update


def test_zone_assignment() -> None:
    assert assign_zone([0, 0, 10, 20], frame_height=100) == "DEALER_ZONE"
    assert assign_zone([0, 80, 10, 100], frame_height=100) == "PLAYER_ZONE"


def test_state_transitions() -> None:
    state = GameState()
    state = update(state, [{"bbox": [0, 0, 10, 10], "label": "Ah"}], frame_height=100)
    assert state.phase == Phase.DEALING
