"""Custom Gymnasium environment for count-aware blackjack with 4 actions."""

from __future__ import annotations

from typing import Dict, Tuple

import gymnasium as gym
import numpy as np
from gymnasium import spaces

from common.hand import Hand
from rl_agent.environment.dealer_logic import should_hit
from rl_agent.environment.shoe_simulator import ShoeSimulator


def _hand_outcome(player_total: int, dealer_total: int) -> float:
    if player_total > 21:
        return -1.0
    if dealer_total > 21:
        return 1.0
    if player_total > dealer_total:
        return 1.0
    if player_total < dealer_total:
        return -1.0
    return 0.0


class BlackjackEnv(gym.Env):
    """Blackjack environment with Stand/Hit/Double/Split action space.

    Observation: [player_total, dealer_upcard, true_count, is_soft, can_split].
    Actions: 0=stand, 1=hit, 2=double, 3=split.
    """

    metadata = {"render_modes": []}

    def __init__(self, num_decks: int = 6, reshuffle_penetration: float = 0.75) -> None:
        super().__init__()
        self.observation_space = spaces.Box(
            low=np.array([4, 1, -10, 0, 0], dtype=np.float32),
            high=np.array([21, 10, 10, 1, 1], dtype=np.float32),
            dtype=np.float32,
        )
        self.action_space = spaces.Discrete(4)
        self.shoe = ShoeSimulator(num_decks=num_decks, reshuffle_penetration=reshuffle_penetration)
        self.player = Hand([])
        self.dealer = Hand([])
        self.bet_units = 1.0

    def _dealer_up_value(self) -> int:
        rank = self.dealer.cards[0].rank if self.dealer.cards else "10"
        if rank == "A":
            return 1
        if rank in {"10", "J", "Q", "K"}:
            return 10
        return int(rank)

    def _obs(self) -> np.ndarray:
        return np.array(
            [
                float(self.player.total()),
                float(self._dealer_up_value()),
                float(np.clip(self.shoe.true_count, -10, 10)),
                float(int(self.player.is_soft())),
                float(int(self.player.is_pair())),
            ],
            dtype=np.float32,
        )

    def _play_dealer(self) -> int:
        while should_hit(self.dealer):
            self.dealer.cards.append(self.shoe.draw())
        return self.dealer.total()

    def _resolve_round(self, player_total: int, bet_multiplier: float = 1.0) -> float:
        dealer_total = self._play_dealer()
        return _hand_outcome(player_total, dealer_total) * bet_multiplier

    def reset(self, *, seed: int | None = None, options: Dict | None = None) -> Tuple[np.ndarray, Dict]:
        """Reset environment to initial two-card deal.

        Args:
            seed: Optional random seed.
            options: Optional reset options.

        Returns:
            Observation and info dict.
        """
        super().reset(seed=seed)
        _ = options
        self.player = Hand([self.shoe.draw(), self.shoe.draw()])
        self.dealer = Hand([self.shoe.draw(), self.shoe.draw()])
        self.bet_units = 1.0
        return self._obs(), {}

    def step(self, action: int) -> Tuple[np.ndarray, float, bool, bool, Dict]:
        """Advance one player decision.

        Args:
            action: Discrete action id.

        Returns:
            Observation, normalized reward, terminated, truncated, info.
        """
        reward = 0.0
        terminated = False
        truncated = False
        info: Dict[str, float] = {}

        if action == 1:  # Hit
            self.player.cards.append(self.shoe.draw())
            if self.player.total() > 21:
                reward = -1.0
                terminated = True

        elif action == 2:  # Double
            if len(self.player.cards) != 2:
                self.player.cards.append(self.shoe.draw())
                if self.player.total() > 21:
                    reward = -1.0
                else:
                    reward = self._resolve_round(self.player.total())
            else:
                self.bet_units = 2.0
                self.player.cards.append(self.shoe.draw())
                if self.player.total() > 21:
                    reward = -2.0
                else:
                    reward = self._resolve_round(self.player.total(), bet_multiplier=2.0)
            terminated = True

        elif action == 3 and self.player.is_pair():  # Split
            left = Hand([self.player.cards[0], self.shoe.draw()])
            right = Hand([self.player.cards[1], self.shoe.draw()])
            left_reward = self._resolve_round(left.total())
            # Dealer resets for independent sampled second outcome in this simplified env.
            self.dealer = Hand([self.shoe.draw(), self.shoe.draw()])
            right_reward = self._resolve_round(right.total())
            reward = left_reward + right_reward
            terminated = True
            info["split_hands"] = 2.0

        else:  # Stand or invalid split
            reward = self._resolve_round(self.player.total())
            terminated = True

        return self._obs(), float(reward), terminated, truncated, info
