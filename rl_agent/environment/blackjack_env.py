"""Custom Gymnasium environment for count-aware blackjack actions."""

from typing import Dict, Tuple

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from common.hand import Hand
from rl_agent.environment.dealer_logic import should_hit
from rl_agent.environment.shoe_simulator import ShoeSimulator


class BlackjackEnv(gym.Env):
    """Blackjack environment with Stand/Hit/Double/Split action space."""

    metadata = {"render_modes": []}

    def __init__(self, num_decks: int = 6, reshuffle_penetration: float = 0.75) -> None:
        super().__init__()
        self.observation_space = spaces.Box(low=np.array([4, 1, -10, 0, 0]), high=np.array([21, 10, 10, 1, 1]), dtype=np.float32)
        self.action_space = spaces.Discrete(4)
        self.shoe = ShoeSimulator(num_decks=num_decks, reshuffle_penetration=reshuffle_penetration)
        self.player = Hand([])
        self.dealer = Hand([])
        self.true_count = 0.0

    def _obs(self) -> np.ndarray:
        dealer_up = self.dealer.cards[0].rank if self.dealer.cards else "10"
        dealer_value = 1 if dealer_up == "A" else 10 if dealer_up in {"10", "J", "Q", "K"} else int(dealer_up)
        can_split = 1 if self.player.is_pair() else 0
        return np.array([self.player.total(), dealer_value, np.clip(self.true_count, -10, 10), int(self.player.is_soft()), can_split], dtype=np.float32)

    def reset(self, *, seed: int | None = None, options: Dict | None = None) -> Tuple[np.ndarray, Dict]:
        super().reset(seed=seed)
        _ = options
        self.player = Hand([self.shoe.draw(), self.shoe.draw()])
        self.dealer = Hand([self.shoe.draw(), self.shoe.draw()])
        self.true_count = 0.0
        return self._obs(), {}

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, Dict]:
        reward = 0.0
        terminated = False
        truncated = False

        if action == 1:  # hit
            self.player.cards.append(self.shoe.draw())
            if self.player.total() > 21:
                reward = -1.0
                terminated = True
        elif action == 2:  # double
            self.player.cards.append(self.shoe.draw())
            terminated = True
            reward = -2.0 if self.player.total() > 21 else 0.0
        elif action == 3 and self.player.is_pair():
            reward = 0.0
            terminated = True
        else:
            terminated = True

        if terminated and self.player.total() <= 21:
            while should_hit(self.dealer):
                self.dealer.cards.append(self.shoe.draw())
            p, d = self.player.total(), self.dealer.total()
            if d > 21 or p > d:
                reward = max(reward, 1.0)
            elif p < d:
                reward = min(reward, -1.0)

        return self._obs(), float(reward), terminated, truncated, {}
