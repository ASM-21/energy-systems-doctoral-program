"""Deferral real option for a lumpy distribution upgrade under load uncertainty.

Teaching model only. A substation or feeder upgrade with capital cost K is
represented by its level annual carrying cost A = K x CRF(r, life), paid at the
end of each year from the year it is built to the end of a T-year study
horizon. Until it is built, each year's peak load L_t above the existing
rating R costs c per MW of exceedance (a stylized proxy for load transfers,
emergency switching, accelerated equipment aging, and expected unserved
energy). Peak load follows a recombining binomial lattice: each year it is
multiplied by u with probability p or by d with probability 1 - p.

The decision at the start of each year is build now or wait one more year.
Building is irreversible. ``optimal_deferral`` solves the optimal stopping
problem exactly by backward induction; ``simulate_policy`` estimates the cost
of any policy by seeded Monte Carlo on the same process, and
``policy_cost_enumerated`` evaluates a policy by enumerating every path, as a
brute-force check for short horizons. All costs are expected present values at
year 0 (lower is better). Parameters in the default case are synthetic.
"""
from __future__ import annotations

import itertools
import math
import random
from dataclasses import dataclass, replace
from typing import Callable

Policy = Callable[[int, float], bool]


def capital_recovery_factor(rate: float, years: int) -> float:
    rate = float(rate)
    if not math.isfinite(rate) or rate <= -1:
        raise ValueError("rate must be finite and greater than -100%")
    if not isinstance(years, int) or isinstance(years, bool) or years <= 0:
        raise ValueError("years must be a positive integer")
    return 1.0 / years if rate == 0 else rate / (1 - (1 + rate) ** (-years))


def _annuity(rate: float, years: int) -> float:
    if years <= 0:
        return 0.0
    return float(years) if rate == 0 else (1 - (1 + rate) ** (-years)) / rate


@dataclass(frozen=True)
class DeferralCase:
    initial_load_mw: float = 46.0
    rating_mw: float = 50.0
    up: float = 1.06
    down: float = 0.99
    p_up: float = 0.5
    horizon_years: int = 20
    capital_cost: float = 10_000_000.0
    asset_life_years: int = 40
    discount_rate: float = 0.07
    overload_cost_per_mw_year: float = 250_000.0

    def __post_init__(self) -> None:
        for name in ("initial_load_mw", "rating_mw", "capital_cost", "overload_cost_per_mw_year"):
            v = float(getattr(self, name))
            if not math.isfinite(v) or v < 0:
                raise ValueError(f"{name} must be finite and nonnegative")
        if not (0 < self.down <= self.up) or not math.isfinite(self.up):
            raise ValueError("need 0 < down <= up")
        if not 0 <= self.p_up <= 1:
            raise ValueError("p_up must be between zero and one")
        if not isinstance(self.horizon_years, int) or self.horizon_years <= 0:
            raise ValueError("horizon_years must be a positive integer")
        capital_recovery_factor(self.discount_rate, self.asset_life_years)

    @property
    def annual_carrying_cost(self) -> float:
        return self.capital_cost * capital_recovery_factor(self.discount_rate, self.asset_life_years)

    @property
    def expected_growth_factor(self) -> float:
        return self.p_up * self.up + (1 - self.p_up) * self.down

    def overload_cost(self, load_mw: float) -> float:
        return self.overload_cost_per_mw_year * max(0.0, load_mw - self.rating_mw)

    def build_cost_at(self, year: int) -> float:
        """PV at ``year`` of carrying costs from ``year`` to the horizon end."""
        return self.annual_carrying_cost * _annuity(self.discount_rate, self.horizon_years - year)

    def load(self, year: int, ups: int) -> float:
        return self.initial_load_mw * self.up ** ups * self.down ** (year - ups)


def symmetric_case(mean_growth: float, spread: float, **kwargs) -> DeferralCase:
    """Case with p = 0.5, up = 1 + g + s, down = 1 + g - s (same mean growth g)."""
    return DeferralCase(up=1 + mean_growth + spread, down=1 + mean_growth - spread, p_up=0.5, **kwargs)


def optimal_deferral(case: DeferralCase) -> dict:
    """Exact optimal build timing by backward induction on the lattice."""
    r, T, p = case.discount_rate, case.horizon_years, case.p_up
    value = [0.0] * (T + 1)
    build = {}
    for t in range(T - 1, -1, -1):
        nxt = value
        value = [0.0] * (t + 1)
        for j in range(t + 1):
            load = case.load(t, j)
            wait = (case.overload_cost(load) + p * nxt[j + 1] + (1 - p) * nxt[j]) / (1 + r)
            build_now = case.build_cost_at(t)
            build[(t, j)] = build_now <= wait
            value[j] = min(build_now, wait)
    v0 = value[0]
    triggers = []
    for t in range(T):
        loads = [case.load(t, j) for j in range(t + 1) if build[(t, j)]]
        triggers.append(min(loads) if loads else None)
    # Forward pass: probability of building in each year under the optimal policy.
    alive = {0: 1.0}
    build_prob = []
    for t in range(T):
        built = sum(prob for j, prob in alive.items() if build[(t, j)])
        build_prob.append(built)
        nxt_alive: dict[int, float] = {}
        for j, prob in alive.items():
            if not build[(t, j)]:
                nxt_alive[j + 1] = nxt_alive.get(j + 1, 0.0) + prob * p
                nxt_alive[j] = nxt_alive.get(j, 0.0) + prob * (1 - p)
        alive = nxt_alive
    build_now_cost = case.build_cost_at(0)
    never = policy_cost(case, lambda t, load: False)
    return {
        "optimal_expected_cost": v0,
        "build_now_cost": build_now_cost,
        "never_build_cost": never,
        "value_of_waiting": build_now_cost - v0,
        "build_at_year_0": build[(0, 0)],
        "trigger_load_by_year": triggers,
        "build_probability_by_year": build_prob,
        "probability_built_within_horizon": sum(build_prob),
        "expected_build_year_if_built": (sum(t * q for t, q in enumerate(build_prob)) / sum(build_prob)
                                         if sum(build_prob) > 0 else None),
        "annual_carrying_cost": case.annual_carrying_cost,
        "_policy": build,
    }


def lattice_policy(solution: dict) -> Policy:
    """Turn a lattice solution's build table into a policy usable by the simulators."""
    table = solution["_policy"]

    def policy(t: int, load: float, _ups: int | None = None) -> bool:
        return table[(t, _ups)]

    policy.uses_ups = True  # type: ignore[attr-defined]
    return policy


def threshold_policy(trigger_mw: float) -> Policy:
    return lambda t, load: load >= trigger_mw - 1e-12


def calendar_policy(build_year: int) -> Policy:
    return lambda t, load: t >= build_year


def _decide(policy: Policy, t: int, load: float, ups: int) -> bool:
    if getattr(policy, "uses_ups", False):
        return policy(t, load, ups)  # type: ignore[call-arg]
    return policy(t, load)


def policy_cost(case: DeferralCase, policy: Policy) -> float:
    """Exact expected PV cost of a Markov policy by backward recursion."""
    r, T, p = case.discount_rate, case.horizon_years, case.p_up
    value = [0.0] * (T + 1)
    for t in range(T - 1, -1, -1):
        nxt = value
        value = []
        for j in range(t + 1):
            load = case.load(t, j)
            if _decide(policy, t, load, j):
                value.append(case.build_cost_at(t))
            else:
                value.append((case.overload_cost(load) + p * nxt[j + 1] + (1 - p) * nxt[j]) / (1 + r))
    return value[0]


def _path_cost(case: DeferralCase, policy: Policy, moves) -> float:
    r = case.discount_rate
    ups, cost = 0, 0.0
    for t in range(case.horizon_years):
        load = case.load(t, ups)
        if _decide(policy, t, load, ups):
            return cost + case.build_cost_at(t) / (1 + r) ** t
        cost += case.overload_cost(load) / (1 + r) ** (t + 1)
        ups += moves[t]
    return cost


def policy_cost_enumerated(case: DeferralCase, policy: Policy) -> float:
    """Brute force: expected cost over all 2^T up/down paths (short horizons only)."""
    if case.horizon_years > 18:
        raise ValueError("enumeration is limited to horizons of 18 years or fewer")
    p, total = case.p_up, 0.0
    for moves in itertools.product((0, 1), repeat=case.horizon_years):
        k = sum(moves)
        total += p ** k * (1 - p) ** (case.horizon_years - k) * _path_cost(case, policy, moves)
    return total


def simulate_policy(case: DeferralCase, policy: Policy, n_paths: int, seed: int) -> dict[str, float]:
    """Seeded Monte Carlo estimate of a policy's expected PV cost."""
    if not isinstance(n_paths, int) or n_paths < 2:
        raise ValueError("n_paths must be an integer of at least 2")
    rng = random.Random(seed)
    costs, built = [], 0
    for _ in range(n_paths):
        moves = [1 if rng.random() < case.p_up else 0 for _ in range(case.horizon_years)]
        c = _path_cost(case, policy, moves)
        costs.append(c)
        ups = 0
        for t in range(case.horizon_years):
            if _decide(policy, t, case.load(t, ups), ups):
                built += 1
                break
            ups += moves[t]
    mean = sum(costs) / n_paths
    var = sum((c - mean) ** 2 for c in costs) / (n_paths - 1)
    return {"mean_cost": mean, "standard_error": math.sqrt(var / n_paths),
            "share_paths_built": built / n_paths, "n_paths": n_paths, "seed": seed}


def best_threshold(case: DeferralCase, candidates) -> dict[str, float]:
    """Exact cost of each constant load trigger; returns the cheapest."""
    results = {float(c): policy_cost(case, threshold_policy(c)) for c in candidates}
    best = min(results, key=lambda c: (results[c], c))
    return {"trigger_mw": best, "expected_cost": results[best]}


def deterministic_plan(case: DeferralCase) -> dict:
    """Plan on the expected-growth path, then evaluate that fixed date under uncertainty.

    The planner assumes load grows by the expected factor every year and picks
    the build year that minimizes cost on that single path. The plan's cost
    under the actual binomial uncertainty is then computed exactly.
    """
    g = case.expected_growth_factor
    r = case.discount_rate
    best_year, best_cost = None, math.inf
    for tau in range(case.horizon_years + 1):
        cost = sum(case.overload_cost(case.initial_load_mw * g ** t) / (1 + r) ** (t + 1) for t in range(tau))
        if tau < case.horizon_years:
            cost += case.build_cost_at(tau) / (1 + r) ** tau
        if cost < best_cost - 1e-9:
            best_year, best_cost = tau, cost
    plan = calendar_policy(best_year) if best_year < case.horizon_years else (lambda t, load: False)
    return {"planned_build_year": best_year, "cost_on_expected_path": best_cost,
            "expected_cost_under_uncertainty": policy_cost(case, plan)}


def with_changes(case: DeferralCase, **changes) -> DeferralCase:
    return replace(case, **changes)
