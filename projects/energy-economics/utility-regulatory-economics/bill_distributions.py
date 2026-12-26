"""Bill distributions for a synthetic sample of customers within one class.

Teaching models only. A class-average bill hides the spread of bill changes
across customers; these functions draw a seeded synthetic sample of annual
energy and billing demand, calibrate a tariff to a class revenue target, and
summarize how a rate change is distributed. The sample is synthetic and is not
an estimate of any utility's customer population.
"""
from __future__ import annotations

import math
import random
from typing import Mapping, Sequence

TARIFF_KEYS = ("fixed_per_month", "energy_per_kwh", "demand_per_kw_month")


def _nn(value: float, name: str) -> float:
    value = float(value)
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and nonnegative")
    return value


def sample_customers(n: int, seed: int, median_kwh: float, sigma: float,
                     load_factor_low: float, load_factor_high: float) -> list[dict[str, float]]:
    """Seeded synthetic customers with lognormal annual kWh and uniform load factor.

    Annual kWh is lognormal with the given median and log standard deviation.
    Each customer's monthly billing demand (kW) is annual kWh / 8,760 divided
    by a load factor drawn uniformly from [load_factor_low, load_factor_high].
    The same ``seed`` always returns the same sample.
    """
    if not isinstance(n, int) or isinstance(n, bool) or n <= 0:
        raise ValueError("n must be a positive integer")
    median_kwh, sigma = _nn(median_kwh, "median_kwh"), _nn(sigma, "sigma")
    if median_kwh <= 0:
        raise ValueError("median_kwh must be positive")
    if not 0 < load_factor_low <= load_factor_high <= 1:
        raise ValueError("load factors must satisfy 0 < low <= high <= 1")
    rng = random.Random(seed)
    mu = math.log(median_kwh)
    customers = []
    for _ in range(n):
        kwh = rng.lognormvariate(mu, sigma)
        lf = rng.uniform(load_factor_low, load_factor_high)
        customers.append({"annual_kwh": kwh, "billing_kw": kwh / 8760.0 / lf})
    return customers


def _tariff(tariff: Mapping[str, float]) -> dict[str, float]:
    if set(tariff) != set(TARIFF_KEYS):
        raise ValueError(f"tariff must contain exactly {sorted(TARIFF_KEYS)}")
    return {k: _nn(tariff[k], k) for k in TARIFF_KEYS}


def annual_bill(customer: Mapping[str, float], tariff: Mapping[str, float], months: int = 12) -> float:
    t = _tariff(tariff)
    kwh = _nn(customer["annual_kwh"], "annual_kwh")
    kw = _nn(customer["billing_kw"], "billing_kw")
    return (t["fixed_per_month"] * months + t["energy_per_kwh"] * kwh
            + t["demand_per_kw_month"] * kw * months)


def calibrate_energy_rate(customers: Sequence[Mapping[str, float]], target_revenue: float,
                          fixed_per_month: float, demand_per_kw_month: float = 0.0,
                          months: int = 12) -> dict[str, float]:
    """Solve the energy rate that makes the sample's bills sum to ``target_revenue``."""
    if not customers:
        raise ValueError("customers must be nonempty")
    target = _nn(target_revenue, "target_revenue")
    fixed, demand = _nn(fixed_per_month, "fixed_per_month"), _nn(demand_per_kw_month, "demand_per_kw_month")
    kwh = sum(_nn(c["annual_kwh"], "annual_kwh") for c in customers)
    kw = sum(_nn(c["billing_kw"], "billing_kw") for c in customers)
    if kwh <= 0:
        raise ValueError("sample energy must be positive")
    residual = target - fixed * months * len(customers) - demand * kw * months
    if residual < 0:
        raise ValueError("fixed and demand charges alone exceed the revenue target")
    return {"fixed_per_month": fixed, "energy_per_kwh": residual / kwh, "demand_per_kw_month": demand}


def percentile(values: Sequence[float], q: float) -> float:
    """Linear-interpolation percentile (q in [0, 100]) between order statistics.

    Matches ``statistics.quantiles(method="inclusive")`` at its cut points.
    """
    data = sorted(float(v) for v in values)
    if not data:
        raise ValueError("values must be nonempty")
    if not 0 <= q <= 100:
        raise ValueError("q must be between 0 and 100")
    position = (len(data) - 1) * q / 100.0
    lower = math.floor(position)
    upper = min(lower + 1, len(data) - 1)
    return data[lower] + (data[upper] - data[lower]) * (position - lower)


def bill_change_distribution(customers: Sequence[Mapping[str, float]],
                             old_tariff: Mapping[str, float], new_tariff: Mapping[str, float],
                             percentiles: Sequence[float] = (10, 25, 50, 75, 90),
                             threshold_pct: float = 10.0) -> dict:
    """Distribution of annual bill changes from ``old_tariff`` to ``new_tariff``.

    Reports mean bills, percentiles of the dollar and percent change, the
    share of customers whose bill rises, the share whose bill rises by more
    than ``threshold_pct`` percent, and the share rising within each usage
    quintile (lowest to highest annual kWh).
    """
    if not customers:
        raise ValueError("customers must be nonempty")
    old = [annual_bill(c, old_tariff) for c in customers]
    new = [annual_bill(c, new_tariff) for c in customers]
    if min(old) <= 0:
        raise ValueError("every old bill must be positive to compute percent changes")
    change = [b - a for a, b in zip(old, new)]
    pct = [100.0 * d / a for d, a in zip(change, old)]
    n = len(customers)
    order = sorted(range(n), key=lambda i: (customers[i]["annual_kwh"], i))
    quintile_rise = []
    for q in range(5):
        members = order[q * n // 5:(q + 1) * n // 5]
        quintile_rise.append(sum(change[i] > 0 for i in members) / len(members) if members else 0.0)
    return {
        "n": n,
        "mean_old_bill": sum(old) / n,
        "mean_new_bill": sum(new) / n,
        "mean_change": sum(change) / n,
        "change_percentiles": {f"p{int(p)}": percentile(change, p) for p in percentiles},
        "pct_change_percentiles": {f"p{int(p)}": percentile(pct, p) for p in percentiles},
        "share_rising": sum(d > 0 for d in change) / n,
        "share_rising_over_threshold": sum(p > threshold_pct for p in pct) / n,
        "threshold_pct": threshold_pct,
        "share_rising_by_usage_quintile": quintile_rise,
    }


def breakeven_kwh(old_tariff: Mapping[str, float], new_tariff: Mapping[str, float],
                  months: int = 12) -> float | None:
    """Annual kWh at which two fixed-plus-energy tariffs give equal bills.

    Only defined when neither tariff has a demand charge and both the fixed
    charges and the energy rates differ; returns None otherwise (with equal
    fixed charges every bill moves in the same direction).
    """
    a, b = _tariff(old_tariff), _tariff(new_tariff)
    if (a["demand_per_kw_month"] or b["demand_per_kw_month"] or a["energy_per_kwh"] == b["energy_per_kwh"]
            or a["fixed_per_month"] == b["fixed_per_month"]):
        return None
    return (b["fixed_per_month"] - a["fixed_per_month"]) * months / (a["energy_per_kwh"] - b["energy_per_kwh"])
