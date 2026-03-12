"""
Adaptive Algorithm using 1-Parameter Logistic (1PL) Item Response Theory.

Key concepts:
  - theta (θ): student's latent ability on a standard normal scale (−3 to +3)
  - b:         item difficulty on the same scale
  - P(θ,b):   probability of a correct response = 1 / (1 + exp(-(θ − b)))

After each response we update theta using the Maximum Likelihood / Newton-Raphson step,
a standard IRT scoring update that moves theta toward the region consistent with the
observed response pattern.
"""

import math
from typing import List
from app.models.session import AnswerRecord


# ─── Difficulty ↔ Theta conversion ────────────────────────────────────────────
# The assignment stores difficulty in [0.1, 1.0].
# We map that linearly to an IRT b-parameter on [−2, +2].

def difficulty_to_theta(difficulty: float) -> float:
    """Map [0.1, 1.0] difficulty → [−2, +2] IRT b scale."""
    return (difficulty - 0.1) / 0.9 * 4.0 - 2.0   # 0.1→−2, 0.55→0, 1.0→+2


def theta_to_difficulty(theta: float) -> float:
    """Map [−2, +2] IRT b scale → [0.1, 1.0] difficulty."""
    difficulty = (theta + 2.0) / 4.0 * 0.9 + 0.1
    return max(0.1, min(1.0, difficulty))


# ─── IRT 1PL functions ─────────────────────────────────────────────────────────

def probability_correct(theta: float, b: float, a: float = 1.0) -> float:
    """
    2PL probability of a correct response.
    a = discrimination (default 1 → reduces to 1PL).
    """
    return 1.0 / (1.0 + math.exp(-a * (theta - b)))


def update_ability(
    current_theta: float,
    answers: List[AnswerRecord],
    learning_rate: float = 0.5,
) -> float:
    """
    Newton-Raphson MLE update for theta given the full response history.

    Δθ = Σ(u_i − P_i) / Σ(P_i * (1 − P_i))

    We cap the update with `learning_rate` to keep early estimates stable.
    """
    if not answers:
        return current_theta

    numerator = 0.0
    denominator = 0.0

    for record in answers:
        b = difficulty_to_theta(record.difficulty)
        p = probability_correct(current_theta, b)
        u = 1.0 if record.is_correct else 0.0
        numerator += u - p
        denominator += p * (1.0 - p)

    if denominator < 1e-6:   # avoid division by zero
        return current_theta

    delta = numerator / denominator
    # Clamp update so theta stays in a reasonable range
    new_theta = current_theta + learning_rate * delta
    return max(-4.0, min(4.0, new_theta))


def select_next_difficulty(theta: float) -> float:
    """
    Maximum Information criterion: the item with difficulty closest to current
    theta carries the most information in the 1PL model.
    We therefore target difficulty = theta_to_difficulty(theta).
    """
    return theta_to_difficulty(theta)
