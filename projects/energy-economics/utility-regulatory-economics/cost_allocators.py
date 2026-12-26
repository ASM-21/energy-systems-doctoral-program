"""Alternative class cost allocators and distribution-plant classification.

Teaching models only. The functions compute class demand determinants from
hourly loads, demand allocation factors (1CP, 4CP, 12CP, NCP, average and
excess), and customer/demand classification splits (minimum system and zero
intercept). They are not a cost-of-service study.
"""
from __future__ import annotations

import math
from typing import Mapping, Sequence

DAYS_PER_MONTH = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
HOURS_PER_YEAR = 24 * sum(DAYS_PER_MONTH)
DEMAND_METHODS = ("1CP", "4CP", "12CP", "NCP", "AE")


def _nn(value: float, name: str) -> float:
    value = float(value)
    if not math.isfinite(value) or value < 0:
        raise ValueError(f"{name} must be finite and nonnegative")
    return value


def month_of_hour(hours: int = HOURS_PER_YEAR) -> list[int]:
    """Month index (0-11) of each hour in a non-leap year starting 1 January."""
    if hours != HOURS_PER_YEAR:
        raise ValueError(f"hourly series must have {HOURS_PER_YEAR} values")
    months = []
    for month, days in enumerate(DAYS_PER_MONTH):
        months.extend([month] * (24 * days))
    return months


def _validate_loads(class_loads: Mapping[str, Sequence[float]]) -> dict[str, list[float]]:
    if not class_loads:
        raise ValueError("class_loads must contain at least one class")
    loads = {}
    length = None
    for name, series in class_loads.items():
        values = [_nn(v, f"{name} load") for v in series]
        if length is None:
            length = len(values)
        elif len(values) != length:
            raise ValueError("every class load series must have the same length")
        loads[str(name)] = values
    if not length:
        raise ValueError("load series must be nonempty")
    return loads


def class_load_determinants(class_loads: Mapping[str, Sequence[float]],
                            month_index: Sequence[int] | None = None,
                            n_summer_cp: int = 4) -> dict:
    """Class and system demand determinants from hourly class loads (MW).

    Returns, per class: energy (MWh), average demand, own non-coincident peak
    (NCP), demand at the annual system peak hour (1CP), and the average of the
    class demand at the monthly system peak hours of (a) the ``n_summer_cp``
    months with the highest monthly system peaks (4CP by default) and (b) all
    twelve months (12CP). Ties for a peak hour go to the earliest hour.
    """
    loads = _validate_loads(class_loads)
    names = list(loads)
    n = len(loads[names[0]])
    months = list(month_index) if month_index is not None else month_of_hour(n)
    if len(months) != n:
        raise ValueError("month_index must match the load series length")
    system = [sum(loads[c][t] for c in names) for t in range(n)]
    peak_hour = max(range(n), key=lambda t: (system[t], -t))
    monthly_peak_hour: dict[int, int] = {}
    for t, m in enumerate(months):
        if m not in monthly_peak_hour or system[t] > system[monthly_peak_hour[m]]:
            monthly_peak_hour[m] = t
    month_order = sorted(monthly_peak_hour, key=lambda m: (-system[monthly_peak_hour[m]], m))
    if not 1 <= n_summer_cp <= len(month_order):
        raise ValueError("n_summer_cp must be between 1 and the number of months")
    cp_months = sorted(month_order[:n_summer_cp])
    all_months = sorted(monthly_peak_hour)
    result = {"classes": {}, "system": {}}
    for c in names:
        series = loads[c]
        energy = sum(series)
        result["classes"][c] = {
            "energy_mwh": energy,
            "average_mw": energy / n,
            "ncp_mw": max(series),
            "cp1_mw": series[peak_hour],
            "cp4_mw": sum(series[monthly_peak_hour[m]] for m in cp_months) / len(cp_months),
            "cp12_mw": sum(series[monthly_peak_hour[m]] for m in all_months) / len(all_months),
        }
    system_energy = sum(system)
    result["system"] = {
        "energy_mwh": system_energy,
        "average_mw": system_energy / n,
        "peak_mw": system[peak_hour],
        "peak_hour": peak_hour,
        "peak_month": months[peak_hour],
        "load_factor": (system_energy / n) / system[peak_hour] if system[peak_hour] > 0 else 0.0,
        "cp_months": cp_months,
        "sum_class_ncp_mw": sum(result["classes"][c]["ncp_mw"] for c in names),
    }
    return result


def _shares(values: Mapping[str, float], name: str) -> dict[str, float]:
    clean = {k: _nn(v, f"{name}/{k}") for k, v in values.items()}
    total = sum(clean.values())
    if total <= 0:
        raise ValueError(f"{name} total must be positive")
    return {k: v / total for k, v in clean.items()}


def demand_allocator(determinants: Mapping, method: str,
                     classes: Sequence[str] | None = None) -> dict[str, float]:
    """Class allocation shares for a demand-related pool.

    ``method`` is one of 1CP, 4CP, 12CP, NCP, or AE (average and excess).
    Average and excess weights the class share of average demand by the
    system load factor LF and the class share of excess demand (NCP minus
    average) by 1 - LF. ``classes`` restricts the allocation to a subset
    (for example, classes served from secondary voltage); the load factor is
    still the whole-system value.
    """
    cls = determinants["classes"]
    names = list(classes) if classes is not None else list(cls)
    if not names or any(c not in cls for c in names):
        raise ValueError("classes must be a nonempty subset of the determinant classes")
    key = {"1CP": "cp1_mw", "4CP": "cp4_mw", "12CP": "cp12_mw", "NCP": "ncp_mw"}
    if method in key:
        return _shares({c: cls[c][key[method]] for c in names}, method)
    if method == "AE":
        lf = float(determinants["system"]["load_factor"])
        if not 0 < lf <= 1:
            raise ValueError("system load factor must be in (0, 1]")
        avg = _shares({c: cls[c]["average_mw"] for c in names}, "average demand")
        excess_raw = {c: max(cls[c]["ncp_mw"] - cls[c]["average_mw"], 0.0) for c in names}
        if sum(excess_raw.values()) <= 0:
            return avg
        excess = _shares(excess_raw, "excess demand")
        return {c: lf * avg[c] + (1 - lf) * excess[c] for c in names}
    raise ValueError(f"method must be one of {DEMAND_METHODS}")


def energy_allocator(determinants: Mapping, classes: Sequence[str] | None = None) -> dict[str, float]:
    cls = determinants["classes"]
    names = list(classes) if classes is not None else list(cls)
    return _shares({c: cls[c]["energy_mwh"] for c in names}, "energy")


def weighted_customer_allocator(customers: Mapping[str, float],
                                weights: Mapping[str, float] | None = None) -> dict[str, float]:
    """Shares by customer count times a per-customer cost weight (default 1)."""
    weights = weights or {c: 1.0 for c in customers}
    if set(weights) != set(customers):
        raise ValueError("weights and customers must name the same classes")
    return _shares({c: _nn(customers[c], f"customers/{c}") * _nn(weights[c], f"weight/{c}")
                    for c in customers}, "weighted customers")


def _validate_inventory(sizes: Sequence[float], unit_costs: Sequence[float],
                        counts: Sequence[float]) -> tuple[list[float], list[float], list[float]]:
    if not sizes or not (len(sizes) == len(unit_costs) == len(counts)):
        raise ValueError("sizes, unit_costs, and counts must have equal nonzero length")
    s = [_nn(v, "size") for v in sizes]
    u = [_nn(v, "unit cost") for v in unit_costs]
    n = [_nn(v, "count") for v in counts]
    if sum(n) <= 0:
        raise ValueError("total count must be positive")
    return s, u, n


def minimum_system_split(sizes: Sequence[float], unit_costs: Sequence[float],
                         counts: Sequence[float]) -> dict[str, float]:
    """Minimum-system classification of an inventory of like units.

    The customer component is the unit cost of the smallest installed size
    times the total number of units; the remainder of the installed cost is
    demand-related. Customer component is capped at the total cost.
    """
    s, u, n = _validate_inventory(sizes, unit_costs, counts)
    total_cost = sum(ui * ni for ui, ni in zip(u, n))
    smallest = min(range(len(s)), key=lambda i: (s[i], i))
    customer = min(u[smallest] * sum(n), total_cost)
    return _split(customer, total_cost, u[smallest])


def zero_intercept_split(sizes: Sequence[float], unit_costs: Sequence[float],
                         counts: Sequence[float]) -> dict[str, float]:
    """Zero-intercept classification by count-weighted least squares.

    Regress cost per unit on unit size with each size category weighted by
    its count. The intercept (the cost of a hypothetical zero-size unit) times
    the total number of units is the customer component, bounded to
    [0, total cost].
    """
    s, u, n = _validate_inventory(sizes, unit_costs, counts)
    w = sum(n)
    sx = sum(ni * si for ni, si in zip(n, s)) / w
    sy = sum(ni * ui for ni, ui in zip(n, u)) / w
    sxx = sum(ni * (si - sx) ** 2 for ni, si in zip(n, s))
    if sxx <= 0:
        raise ValueError("zero-intercept regression needs at least two distinct sizes")
    slope = sum(ni * (si - sx) * (ui - sy) for ni, si, ui in zip(n, s, u)) / sxx
    intercept = sy - slope * sx
    total_cost = sum(ui * ni for ui, ni in zip(u, n))
    customer = min(max(intercept * w, 0.0), total_cost)
    result = _split(customer, total_cost, intercept)
    result["slope_per_size_unit"] = slope
    return result


def _split(customer: float, total_cost: float, unit_value: float) -> dict[str, float]:
    if total_cost <= 0:
        raise ValueError("inventory total cost must be positive")
    return {
        "total_cost": total_cost,
        "customer_cost": customer,
        "demand_cost": total_cost - customer,
        "customer_fraction": customer / total_cost,
        "customer_unit_cost": unit_value,
    }


def allocate_with_factors(pools: Mapping[str, float],
                          factors: Mapping[str, Mapping[str, float]]) -> dict[str, dict[str, float]]:
    """Allocate each pool with precomputed shares; each share set must sum to one."""
    if set(pools) != set(factors):
        raise ValueError("pools and factors must name the same pools")
    out = {}
    for pool, cost in pools.items():
        cost = _nn(cost, f"{pool} cost")
        shares = {k: _nn(v, f"{pool}/{k} share") for k, v in factors[pool].items()}
        if not shares or not math.isclose(sum(shares.values()), 1.0, rel_tol=0, abs_tol=1e-9):
            raise ValueError(f"{pool} shares must sum to one")
        out[pool] = {k: cost * v for k, v in shares.items()}
    return out
