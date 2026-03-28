"""Training callback helpers for periodic checkpoints and logging."""

from pathlib import Path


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
