"""PPO agent construction and curriculum utilities."""

from dataclasses import dataclass
from typing import Dict


@dataclass
class PPOConfig:
    """Container for PPO hyperparameters."""

    total_timesteps: int
    learning_rate: float
    n_steps: int
    batch_size: int
    gamma: float


def build_agent(config: Dict[str, float]) -> PPOConfig:
    """Return lightweight PPO config placeholder.

    Args:
        config: Raw config dictionary.

    Returns:
        Parsed PPOConfig.
    """
    return PPOConfig(
        total_timesteps=int(config["total_timesteps"]),
        learning_rate=float(config["learning_rate"]),
        n_steps=int(config["n_steps"]),
        batch_size=int(config["batch_size"]),
        gamma=float(config["gamma"]),
    )
