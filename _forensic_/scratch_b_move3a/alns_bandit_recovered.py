# alns_bandit.py
"""
UCB1 Bandit with EWMA-based non-stationarity handling for ALNS operator selection.

Design:
  - Independent bandit per operator pool (destroy pool, repair pool).
  - EWMA update: Q(a) ← (1-λ)·Q(a) + λ·reward, n(a) ← (1-λ)·n(a) + λ.
  - UCB score: Q(a) + C·sqrt(ln(T)/n(a)), where T = sum of decayed counts.
  - Deterministic tie-breaking (lowest index wins) for reproducibility.
  - Cold-start: every arm sampled at least once before UCB kicks in.
"""
import math
import random
from typing import List, Optional


class UCB1Bandit:
    __slots__ = ("n_arms", "Q", "n", "total_pulls", "lam", "C", "names",
                 "_forced_arm_queue")

    def __init__(
        self,
        n_arms: int,
        lam: float = 0.05,
        C: float = 1.0,
        arm_names: Optional[List[str]] = None,
    ):
        """
        Args:
            n_arms: Number of operator arms in this pool.
            lam: EWMA decay rate. ~0.05 → memory ≈ 20 recent iterations.
            C: UCB exploration constant. 1.0 is conservative; increase for
               more exploration.
            arm_names: Optional labels for telemetry.
        """
        if n_arms < 1:
            raise ValueError("n_arms must be >= 1")
        self.n_arms = n_arms
        self.Q = [0.0] * n_arms          # EWMA mean reward per arm
        self.n = [0.0] * n_arms          # EWMA effective sample count
        self.total_pulls = 0             # Raw pull count (for ln(T) numerator)
        self.lam = lam
        self.C = C
        self.names = arm_names or [f"arm_{i}" for i in range(n_arms)]
        # Cold-start: force one pull per arm before UCB kicks in.
        self._forced_arm_queue = list(range(n_arms))

    def select(self) -> int:
        """
        Select an arm. Returns arm index.

        Cold-start phase: each arm pulled once (in index order).
        Steady-state: UCB1 with EWMA-decayed counts.
        """
        # Cold-start
        if self._forced_arm_queue:
            return self._forced_arm_queue.pop(0)

        # UCB1 with EWMA counts. Guard against n[a] == 0 (shouldn't happen
        # post-cold-start, but defensive).
        log_T = math.log(max(self.total_pulls, 2))
        best_arm = 0
        best_score = -math.inf
        for a in range(self.n_arms):
            n_a = self.n[a]
            if n_a <= 1e-9:
                # Force-pull an arm whose effective count decayed near zero.
                return a
            ucb = self.Q[a] + self.C * math.sqrt(log_T / n_a)
            if ucb > best_score:
                best_score = ucb
                best_arm = a
        return best_arm

    def update(self, arm: int, reward: float) -> None:
        """
        EWMA update after observing reward for `arm`.
        """
        if arm < 0 or arm >= self.n_arms:
            raise IndexError(f"arm {arm} out of range [0, {self.n_arms})")
        lam = self.lam
        self.Q[arm] = (1.0 - lam) * self.Q[arm] + lam * reward
        # Decay all counts, then bump the pulled arm by lam (equivalent to
        # incrementing by 1 and then decaying — but ordering matters for
        # numerical stability).
        for a in range(self.n_arms):
            self.n[a] *= (1.0 - lam)
        self.n[arm] += lam
        self.total_pulls += 1

    def snapshot(self) -> dict:
        """Serialize for telemetry."""
        return {
            "Q": list(self.Q),
            "n": list(self.n),
            "total_pulls": self.total_pulls,
            "names": list(self.names),
        }


def compute_reward(
    prev_score: float,
    new_score: float,
    global_best: float,
    accepted: bool,
    iter_seconds: float,
    time_normalize: bool = False,
) -> float:
    """
    Compute reward for an operator pair based on move outcome.

    Reward tiers (magnitude-normalized):
      - New global best:      σ_1 + α·(delta / global_best)
      - Local improvement:    σ_2 + β·(delta / prev_score)
      - Accepted worse:       σ_3
      - Rejected:             0

    Args:
        prev_score: Score before the move.
        new_score: Score after the move (may be inf on eval failure).
        global_best: Current best-known score (used for normalization).
        accepted: SA acceptance outcome.
        iter_seconds: Wall-clock time of this iteration.
        time_normalize: If True, divides reward by iter_seconds (Option C).

    Returns:
        Non-negative float reward.
    """
    # Guard against pathological inputs
    if new_score == float("inf") or not math.isfinite(new_score):
        return 0.0

    SIGMA_1, ALPHA = 3.0, 100.0
    SIGMA_2, BETA = 1.0, 20.0
    SIGMA_3 = 0.3

    delta = prev_score - new_score  # positive = improvement

    if new_score < global_best and delta > 0:
        # New global best
        norm = max(global_best, 1.0)
        reward = SIGMA_1 + ALPHA * (delta / norm)
    elif delta > 0:
        # Local improvement
        norm = max(prev_score, 1.0)
        reward = SIGMA_2 + BETA * (delta / norm)
    elif accepted:
        # Accepted worse (diversification credit)
        reward = SIGMA_3
    else:
        reward = 0.0

    if time_normalize:
        reward = reward / max(iter_seconds, 0.01)

    # Cap reward to prevent single moves from dominating
    return min(reward, 100.0)
