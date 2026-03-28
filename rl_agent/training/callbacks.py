"""Training callback helpers for periodic checkpoints and metric logging."""

from __future__ import annotations

from pathlib import Path
from typing import List

try:
    from stable_baselines3.common.callbacks import BaseCallback
except Exception:  # pragma: no cover
    BaseCallback = object  # type: ignore[misc,assignment]


class CheckpointAndMetricsCallback(BaseCallback):
    """Save checkpoints periodically and track episodic rewards."""

    def __init__(self, models_dir: Path, save_freq: int = 500_000, verbose: int = 0) -> None:
        super().__init__(verbose=verbose)
        self.models_dir = models_dir
        self.save_freq = save_freq
        self.recent_rewards: List[float] = []
        self.models_dir.mkdir(parents=True, exist_ok=True)

    def _on_step(self) -> bool:
        rewards = self.locals.get("rewards")
        if rewards is not None:
            try:
                self.recent_rewards.extend([float(x) for x in rewards])
            except TypeError:
                self.recent_rewards.append(float(rewards))

        if self.n_calls % self.save_freq == 0:
            checkpoint = self.models_dir / f"ppo_step_{self.num_timesteps}.zip"
            self.model.save(str(checkpoint))
        return True


def checkpoint_path(models_dir: Path, step: int) -> Path:
    """Build checkpoint output path.

    Args:
        models_dir: Models directory.
        step: Current timestep.

    Returns:
        Path for checkpoint file.
    """
    models_dir.mkdir(parents=True, exist_ok=True)
    return models_dir / f"ppo_step_{step}.zip"
