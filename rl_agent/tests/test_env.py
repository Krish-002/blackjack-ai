"""Tests for BlackjackEnv API and spaces."""

from rl_agent.environment.blackjack_env import BlackjackEnv


def test_env_shapes_and_step() -> None:
    env = BlackjackEnv()
    obs, info = env.reset()
    assert obs.shape == (5,)
    assert isinstance(info, dict)
    next_obs, reward, terminated, truncated, _ = env.step(0)
    assert next_obs.shape == (5,)
    assert -2.0 <= reward <= 2.0
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)


def test_true_count_in_observation_range() -> None:
    env = BlackjackEnv()
    obs, _ = env.reset()
    assert -10 <= obs[2] <= 10
