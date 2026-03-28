"""PPO agent setup helpers using stable-baselines3."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

try:
    from stable_baselines3 import PPO
except Exception:  # pragma: no cover
    PPO = None


@dataclass
class PPOConfig:
    """Container for PPO hyperparameters."""

    total_timesteps: int
    learning_rate: float
    n_steps: int
    batch_size: int
    gamma: float


def build_config(config: Dict[str, float]) -> PPOConfig:
    """Parse raw dict into typed PPOConfig."""
    return PPOConfig(
        total_timesteps=int(config["total_timesteps"]),
        learning_rate=float(config["learning_rate"]),
        n_steps=int(config["n_steps"]),
        batch_size=int(config["batch_size"]),
        gamma=float(config["gamma"]),
    )


def build_agent(env: Any, config: PPOConfig) -> Any:
    """Construct PPO agent when dependency is installed.

    Args:
        env: Gymnasium-compatible environment.
        config: PPO configuration.

    Returns:
        PPO model instance.
    """
    if PPO is None:
        raise ImportError("stable-baselines3 is required for PPO training")

    return PPO(
        policy="MlpPolicy",
        env=env,
        learning_rate=config.learning_rate,
        n_steps=config.n_steps,
        batch_size=config.batch_size,
        gamma=config.gamma,
        verbose=1,
    )
