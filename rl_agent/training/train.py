"""Main training entrypoint implementing two-phase PPO curriculum."""

from __future__ import annotations

import argparse
from pathlib import Path

import yaml

from rl_agent.agents.ppo_agent import build_agent, build_config
from rl_agent.environment.blackjack_env import BlackjackEnv
from rl_agent.training.callbacks import CheckpointAndMetricsCallback
from rl_agent.training.evaluate import evaluate_policy

try:
    import gymnasium as gym
    import numpy as np
except Exception:  # pragma: no cover
    gym = None
    np = None


class PhaseOneObservationWrapper(gym.ObservationWrapper if gym else object):  # type: ignore[misc]
    """Expose only player total + dealer upcard during phase-one curriculum."""

    def __init__(self, env):
        super().__init__(env)
        self.observation_space = gym.spaces.Box(low=np.array([4, 1], dtype=np.float32), high=np.array([21, 10], dtype=np.float32), dtype=np.float32)

    def observation(self, observation):
        return np.array([observation[0], observation[1]], dtype=np.float32)


def train(config_path: Path) -> dict:
    """Execute two-phase curriculum PPO training.

    Args:
        config_path: Path to RL config.

    Returns:
        Dictionary of evaluation metrics.
    """
    config = yaml.safe_load(config_path.read_text())
    ppo_cfg = build_config(config["ppo"])

    if gym is None or np is None:
        raise ImportError("gymnasium and numpy are required for training")

    phase1_steps = int(config["curriculum"]["phase1_steps"])
    phase2_steps = int(config["curriculum"]["phase2_steps"])
    checkpoint_every = int(config["checkpoint_every"])
    models_dir = Path("rl_agent/models")

    full_env = BlackjackEnv(
        num_decks=int(config.get("num_decks", 6)),
        reshuffle_penetration=float(config.get("reshuffle_penetration", 0.75)),
    )
    phase1_env = PhaseOneObservationWrapper(
        BlackjackEnv(
            num_decks=int(config.get("num_decks", 6)),
            reshuffle_penetration=float(config.get("reshuffle_penetration", 0.75)),
        )
    )

    callback = CheckpointAndMetricsCallback(models_dir=models_dir, save_freq=checkpoint_every)

    phase1_model = build_agent(phase1_env, ppo_cfg)
    phase1_model.learn(total_timesteps=phase1_steps, callback=callback)

    # Phase 2: initialize fresh model on full state. In production this can transfer shared net weights.
    phase2_model = build_agent(full_env, ppo_cfg)
    phase2_model.learn(total_timesteps=phase2_steps, callback=callback)

    best_model_path = models_dir / "best_model.zip"
    phase2_model.save(str(best_model_path))

    metrics = evaluate_policy(phase2_model, episodes=2_000)
    print("Evaluation metrics:", metrics)
    return metrics


def parse_args() -> argparse.Namespace:
    """Parse command-line arguments.

    Returns:
        Parsed args namespace.
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    train(args.config)
