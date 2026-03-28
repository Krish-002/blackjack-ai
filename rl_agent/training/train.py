"""Main training entrypoint implementing two-phase PPO curriculum."""

import argparse
from pathlib import Path

import yaml

from rl_agent.agents.ppo_agent import build_agent
from rl_agent.training.callbacks import checkpoint_path


def train(config_path: Path) -> None:
    """Execute curriculum training workflow placeholder.

    Args:
        config_path: Path to RL config.

    Returns:
        None.
    """
    config = yaml.safe_load(config_path.read_text())
    ppo_cfg = build_agent(config["ppo"])
    phase1 = int(config["curriculum"]["phase1_steps"])
    phase2 = int(config["curriculum"]["phase2_steps"])
    every = int(config["checkpoint_every"])
    models_dir = Path("rl_agent/models")

    print(f"Phase 1 timesteps: {phase1}")
    print(f"Phase 2 timesteps: {phase2}")
    for step in range(every, ppo_cfg.total_timesteps + 1, every):
        path = checkpoint_path(models_dir, step)
        path.write_text("placeholder checkpoint")
        print(f"Saved checkpoint: {path}")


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
