"""Evaluation helpers for PPO vs baseline comparison."""

from __future__ import annotations

from typing import Any, Dict

from common.card import Card
from common.hand import Hand
from rl_agent.agents.baseline_agent import BasicStrategyBaseline
from rl_agent.environment.blackjack_env import BlackjackEnv


ACTION_TO_INDEX = {"STAND": 0, "HIT": 1, "DOUBLE": 2, "SPLIT": 3}


def summarize_results(win_rate: float, avg_ev: float, baseline_ev: float) -> Dict[str, float]:
    """Return aggregate evaluation metrics."""
    return {
        "win_rate": win_rate,
        "avg_ev": avg_ev,
        "baseline_ev": baseline_ev,
        "ev_delta": avg_ev - baseline_ev,
    }


def _dealer_upcard_from_obs(obs: Any) -> Card:
    value = int(obs[1])
    rank = "A" if value == 1 else str(value)
    return Card(rank=rank, suit="s", hi_lo_value=-1 if value in {1, 10} else (1 if 2 <= value <= 6 else 0))


def evaluate_policy(model: Any, episodes: int = 10_000) -> Dict[str, float]:
    """Evaluate trained model against baseline EV and win rate.

    Args:
        model: Trained PPO model exposing `predict`.
        episodes: Number of evaluation episodes.

    Returns:
        Metrics dictionary.
    """
    env = BlackjackEnv()
    baseline = BasicStrategyBaseline()

    model_rewards = []
    baseline_rewards = []
    model_wins = 0

    for _ in range(episodes):
        obs, _ = env.reset()
        done = False
        ep_reward = 0.0
        while not done:
            action, _ = model.predict(obs, deterministic=True)
            obs, reward, terminated, truncated, _ = env.step(int(action))
            done = terminated or truncated
            ep_reward += float(reward)
        model_rewards.append(ep_reward)
        if ep_reward > 0:
            model_wins += 1

        obs2, _ = env.reset()
        player_total = int(obs2[0])
        dealer = _dealer_upcard_from_obs(obs2)
        # Baseline hand reconstruction is approximate for comparison consistency.
        pseudo_hand = Hand([Card("10", "h", -1), Card(str(max(2, min(10, player_total - 10))), "d", 0)])
        action = baseline.act(pseudo_hand, dealer, can_double=True, can_split=int(obs2[4]) == 1)
        _, reward2, _, _, _ = env.step(action)
        baseline_rewards.append(float(reward2))

    avg_ev = sum(model_rewards) / max(len(model_rewards), 1)
    baseline_ev = sum(baseline_rewards) / max(len(baseline_rewards), 1)
    win_rate = model_wins / max(len(model_rewards), 1)
    return summarize_results(win_rate=win_rate, avg_ev=avg_ev, baseline_ev=baseline_ev)
