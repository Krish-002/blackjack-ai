"""Evaluation helpers for PPO vs baseline comparison."""

from typing import Dict


def summarize_results(win_rate: float, avg_ev: float, baseline_ev: float) -> Dict[str, float]:
    """Return aggregate evaluation metrics.

    Args:
        win_rate: Agent win rate.
        avg_ev: Agent average EV.
        baseline_ev: Baseline agent EV.

    Returns:
        Metrics dictionary.
    """
    return {
        "win_rate": win_rate,
        "avg_ev": avg_ev,
        "baseline_ev": baseline_ev,
        "ev_delta": avg_ev - baseline_ev,
    }
