"""Tests for BlackjackEnv API and spaces."""

from rl_agent.environment.blackjack_env import BlackjackEnv


def test_env_shapes_and_step() -> None:
    env = BlackjackEnv()
    obs, info = env.reset()
    assert obs.shape == (5,)
    assert isinstance(info, dict)
    next_obs, reward, terminated, truncated, _ = env.step(0)
    assert next_obs.shape == (5,)
    assert -2.0 <= reward <= 1.0
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)
