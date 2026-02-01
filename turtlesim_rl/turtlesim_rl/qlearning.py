"""
Q-learning logic: shared Q-tables per type, action selection, and Q-updates.
All predators share one Q-table; all prey share one Q-table (learn from each other).
"""

import random
from collections import defaultdict

from .constants import N_ACTIONS, ALPHA, GAMMA, EPSILON_MIN, EPSILON_DECAY, EPSILON_DECAY_EPISODE


def _default_q_list():
    """Small random init so agents don't all pick action 0 when Q are equal."""
    return [0.0 + (random.random() - 0.5) * 0.01 for _ in range(N_ACTIONS)]


class QLearningManager:
    """Manages shared Q-tables and epsilon for predators and prey."""

    def __init__(self, predator_names: list, prey_names: list, epsilon_start: float):
        self.predator_names = predator_names
        self.prey_names = prey_names
        self.epsilon = epsilon_start
        # Single shared Q-table per type so agents learn from each other's experiences
        self._Q_predator: dict[int, list[float]] = defaultdict(_default_q_list)
        self._Q_prey: dict[int, list[float]] = defaultdict(_default_q_list)

    def select_action(self, name: str, state: int, is_predator: bool) -> int:
        Q = self._Q_predator if is_predator else self._Q_prey
        q_vals = Q[state]
        if random.random() < self.epsilon:
            return random.randint(0, N_ACTIONS - 1)
        # Break ties randomly so we don't always pick action 0 when all Q equal
        max_q = max(q_vals)
        best = [i for i in range(N_ACTIONS) if q_vals[i] == max_q]
        return random.choice(best)

    def update_predator(
        self,
        name: str,
        s: int,
        a: int,
        r: float,
        s_next: int,
    ):
        Q = self._Q_predator
        old_q = Q[s][a]
        max_next = max(Q[s_next])
        Q[s][a] = old_q + ALPHA * (r + GAMMA * max_next - old_q)

    def update_prey(
        self,
        name: str,
        s: int,
        a: int,
        r: float,
        s_next: int | None,
    ):
        Q = self._Q_prey
        old_q = Q[s][a]
        max_next = max(Q[s_next]) if s_next is not None else 0.0  # terminal (caught)
        Q[s][a] = old_q + ALPHA * (r + GAMMA * max_next - old_q)

    def decay_epsilon_step(self):
        self.epsilon = max(EPSILON_MIN, self.epsilon * EPSILON_DECAY)

    def decay_epsilon_episode(self):
        self.epsilon = max(EPSILON_MIN, self.epsilon * EPSILON_DECAY_EPISODE)
