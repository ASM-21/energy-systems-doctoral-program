"""Resource adequacy, accreditation and capacity-market teaching model.

Everything here is synthetic and uses only the Python standard library.
The model is a single-area, copper-plate, hour-independent probabilistic
adequacy screen: generator outages are independent two-state events,
load and solar are deterministic 8,760-hour profiles, and there is no
transmission, storage, demand response, maintenance scheduling,
weather-driven outage correlation or emergency procedure. Its outputs
are not PJM or utility reliability estimates.
"""
from __future__ import annotations

import argparse
import json
import math
from bisect import bisect_left
from dataclasses import dataclass
from typing import Iterable, Sequence

HOURS_PER_YEAR = 8760
DAYS_PER_YEAR = 365


@dataclass(frozen=True)
class Unit:
    """A two-state thermal unit with an integer-MW capacity."""

    name: str
    capacity_mw: int
    forced_outage_rate: float

    def validate(self) -> None:
        if not isinstance(self.capacity_mw, int) or self.capacity_mw <= 0:
            raise ValueError(f"{self.name}: capacity_mw must be a positive integer")
        if not 0.0 <= self.forced_outage_rate < 1.0:
            raise ValueError(f"{self.name}: forced_outage_rate must be in [0, 1)")


# ---------------------------------------------------------------------------
# Capacity outage probability table
# ---------------------------------------------------------------------------

def capacity_outage_table(units: Iterable[Unit]) -> list[float]:
    """Return p[k] = P(exactly k MW on forced outage), by exact convolution."""
    table = [1.0]
    for unit in units:
        unit.validate()
        q = unit.forced_outage_rate
        c = unit.capacity_mw
        new = [0.0] * (len(table) + c)
        for k, p in enumerate(table):
            if p == 0.0:
                continue
            new[k] += p * (1.0 - q)
            new[k + c] += p * q
        table = new
    return table


@dataclass
class AvailableCapacity:
    """Distribution of available capacity with O(1) shortfall queries."""

    total_mw: int
    prob: list[float]  # prob[a] = P(available == a MW)

    def __post_init__(self) -> None:
        self._cdf: list[float] = []  # cdf[a] = P(available <= a)
        self._first: list[float] = []  # first[a] = sum_{b<=a} b * P(b)
        run_p = 0.0
        run_m = 0.0
        for a, p in enumerate(self.prob):
            run_p += p
            run_m += a * p
            self._cdf.append(run_p)
            self._first.append(run_m)

    @classmethod
    def from_units(cls, units: Sequence[Unit]) -> "AvailableCapacity":
        outage = capacity_outage_table(units)
        total = len(outage) - 1
        prob = [outage[total - a] for a in range(total + 1)]
        return cls(total_mw=total, prob=prob)

    def _index_below(self, x: float) -> int:
        """Largest integer a with a < x, clipped to [-1, total]."""
        a = math.ceil(x) - 1
        return max(-1, min(a, self.total_mw))

    def prob_short(self, load_mw: float) -> float:
        """P(available < load)."""
        a = self._index_below(load_mw)
        return 0.0 if a < 0 else self._cdf[a]

    def expected_shortfall(self, load_mw: float) -> float:
        """E[max(load - available, 0)] in MW."""
        a = self._index_below(load_mw)
        if a < 0:
            return 0.0
        return load_mw * self._cdf[a] - self._first[a]

    def mean_available(self) -> float:
        return self._first[-1]


# ---------------------------------------------------------------------------
# Synthetic profiles
# ---------------------------------------------------------------------------

def synthetic_load_profile(peak_mw: float = 1000.0) -> list[float]:
    """Deterministic 8,760-hour load with a summer late-afternoon peak (hour 17)."""
    raw = []
    for d in range(DAYS_PER_YEAR):
        summer = max(0.0, math.cos(2.0 * math.pi * (d - 200) / DAYS_PER_YEAR))
        winter = max(0.0, math.cos(2.0 * math.pi * (d - 20) / DAYS_PER_YEAR))
        weather = 0.04 * math.sin(2.0 * math.pi * d / 9.3) + 0.03 * math.sin(2.0 * math.pi * d / 23.7)
        season = 0.58 + 0.30 * summer ** 2 + 0.12 * winter ** 2 + weather * (0.4 + summer)
        for t in range(24):
            evening = math.exp(-((t - 17.0) / 3.2) ** 2)
            morning = math.exp(-((t - 8.0) / 2.0) ** 2)
            daily = 0.72 + 0.28 * evening + 0.08 * morning * (0.3 + winter)
            raw.append(season * daily)
    scale = peak_mw / max(raw)
    return [r * scale for r in raw]


def synthetic_solar_profile(nameplate_mw: float = 1.0) -> list[float]:
    """Deterministic solar output (MW) peaking at solar noon, longer days in summer."""
    out = []
    for d in range(DAYS_PER_YEAR):
        summer = math.cos(2.0 * math.pi * (d - 172) / DAYS_PER_YEAR)
        half_day = 6.0 + 1.6 * summer  # hours from solar noon (12:30) to sunset
        clear = 0.80 + 0.12 * summer - 0.15 * max(0.0, math.sin(2.0 * math.pi * d / 5.1))
        for t in range(24):
            x = (t + 0.5 - 12.5) / half_day
            shape = math.cos(0.5 * math.pi * x) if abs(x) < 1.0 else 0.0
            out.append(nameplate_mw * max(0.0, clear) * shape ** 1.3)
    return out


def default_fleet() -> list[Unit]:
    """Synthetic 1,250 MW fleet: 3 x 150, 7 x 80 and 8 x 30 MW."""
    units = [Unit(f"Baseload-{i}", 150, 0.06) for i in range(1, 4)]
    units += [Unit(f"Combined-cycle-{i}", 80, 0.05) for i in range(1, 8)]
    units += [Unit(f"Peaker-{i}", 30, 0.08) for i in range(1, 9)]
    return units


def ucap_mw(units: Iterable[Unit]) -> float:
    """Unforced capacity: installed MW times (1 - forced outage rate)."""
    return sum(u.capacity_mw * (1.0 - u.forced_outage_rate) for u in units)


# ---------------------------------------------------------------------------
# Reliability metrics
# ---------------------------------------------------------------------------

def reliability_metrics(
    cap: AvailableCapacity,
    load: Sequence[float],
    resource: Sequence[float] | None = None,
    added_load_mw: float = 0.0,
    added_perfect_mw: float = 0.0,
) -> dict[str, float]:
    """LOLH (h/yr), LOLE (d/yr at daily peak net load), EUE (MWh/yr)."""
    n = len(load)
    if n % 24 != 0:
        raise ValueError("load must contain whole days")
    if resource is not None and len(resource) != n:
        raise ValueError("resource profile length must match load")
    lolh = 0.0
    eue = 0.0
    lole_days = 0.0
    for day in range(n // 24):
        peak_net = -math.inf
        for h in range(day * 24, day * 24 + 24):
            net = load[h] + added_load_mw - added_perfect_mw
            if resource is not None:
                net -= resource[h]
            lolh += cap.prob_short(net)
            eue += cap.expected_shortfall(net)
            peak_net = max(peak_net, net)
        lole_days += cap.prob_short(peak_net)
    return {"lolh_hours_per_year": lolh, "lole_days_per_year": lole_days, "eue_mwh_per_year": eue}


def _bisect(fn, lo: float, hi: float, target: float, tol: float = 1e-3, increasing: bool = True) -> float:
    """Find x in [lo, hi] where a monotone fn crosses target.

    Returns the bracket end on the satisfying side, so a step function
    never comes back on the side that misses: for an increasing fn the
    result has fn(x) < target (the largest such x, to tol); for a
    decreasing fn it has fn(x) < target (the smallest such x, to tol).
    """
    flo, fhi = fn(lo), fn(hi)
    if increasing and not (flo <= target <= fhi):
        raise ValueError("target not bracketed")
    if not increasing and not (fhi <= target <= flo):
        raise ValueError("target not bracketed")
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        fm = fn(mid)
        if (fm < target) == increasing:
            lo = mid
        else:
            hi = mid
        if hi - lo < tol:
            break
    return lo if increasing else hi


def perfect_capacity_for_target(
    cap: AvailableCapacity,
    load: Sequence[float],
    target_lole_days: float = 0.1,
    resource: Sequence[float] | None = None,
) -> float:
    """Perfect (always-available) MW to add, or remove if negative, to reach the LOLE target.

    Available capacity is integer MW, so day-based LOLE is a step function
    of added capacity; the result is (to 0.001 MW) the smallest addition
    that brings LOLE to the target or below.
    """
    def lole(x: float) -> float:
        return reliability_metrics(cap, load, resource, added_perfect_mw=x)["lole_days_per_year"]

    return _bisect(lole, -cap.total_mw, cap.total_mw, target_lole_days, increasing=False)


def elcc_mw(
    cap: AvailableCapacity,
    load: Sequence[float],
    resource: Sequence[float],
    base_resource: Sequence[float] | None = None,
    metric: str = "eue_mwh_per_year",
) -> float:
    """Load-carrying ELCC (Garver): extra constant load the resource lets the
    system serve at the base system's reliability level."""
    base = reliability_metrics(cap, load, base_resource)[metric]
    combined = list(resource) if base_resource is None else [a + b for a, b in zip(resource, base_resource)]

    def metric_with(x: float) -> float:
        return reliability_metrics(cap, load, combined, added_load_mw=x)[metric]

    upper = max(resource) + 1.0
    return _bisect(metric_with, 0.0, upper, base, increasing=True)


def added_units_elcc_mw(
    fleet: Sequence[Unit], load: Sequence[float], new_units: Sequence[Unit], metric: str = "eue_mwh_per_year"
) -> float:
    """ELCC of adding thermal units to the fleet, by load-carrying capability."""
    base_cap = AvailableCapacity.from_units(fleet)
    base = reliability_metrics(base_cap, load)[metric]
    new_cap = AvailableCapacity.from_units(list(fleet) + list(new_units))

    def value(x: float) -> float:
        return reliability_metrics(new_cap, load, added_load_mw=x)[metric]

    upper = sum(u.capacity_mw for u in new_units) + 1.0
    return _bisect(value, 0.0, upper, base, increasing=True)


def solar_elcc_tranches(
    cap: AvailableCapacity,
    load: Sequence[float],
    tranche_mw: float,
    tranches: int,
    metric: str = "eue_mwh_per_year",
) -> list[dict[str, float]]:
    """Marginal and average ELCC for successive equal solar tranches.

    Every cumulative ELCC is measured against the base fleet's reliability
    without solar; a tranche's marginal ELCC is the difference between
    adjacent cumulative values, so marginal values sum to the cumulative.
    """
    unit_profile = synthetic_solar_profile(1.0)
    rows = []
    previous = 0.0
    for k in range(1, tranches + 1):
        fleet_solar = [tranche_mw * k * s for s in unit_profile]
        cumulative = elcc_mw(cap, load, fleet_solar, metric=metric)
        marginal = cumulative - previous
        previous = cumulative
        rows.append({
            "tranche": k,
            "installed_mw": tranche_mw * k,
            "marginal_elcc_mw": marginal,
            "marginal_elcc_pct": 100.0 * marginal / tranche_mw,
            "cumulative_elcc_mw": cumulative,
            "average_elcc_pct": 100.0 * cumulative / (tranche_mw * k),
        })
    return rows


# ---------------------------------------------------------------------------
# Economics: reliability optimum, missing money, capacity demand curve
# ---------------------------------------------------------------------------

def optimal_perfect_capacity(
    cap: AvailableCapacity,
    load: Sequence[float],
    cone_per_mw_year: float,
    voll_per_mwh: float,
    span_mw: float = 600.0,
) -> dict[str, float]:
    """Minimize CONE * K + VOLL * EUE(K) over perfect capacity K added (K < 0 retires).

    Uses the first-order condition dEUE/dK = -LOLH(K): at the optimum,
    expected shortage hours equal CONE / VOLL.
    """
    target_lolh = cone_per_mw_year / voll_per_mwh

    def lolh(x: float) -> float:
        return reliability_metrics(cap, load, added_perfect_mw=x)["lolh_hours_per_year"]

    k_star = _bisect(lolh, -span_mw, span_mw, target_lolh, increasing=False)
    at = reliability_metrics(cap, load, added_perfect_mw=k_star)
    return {
        "target_lolh_hours_per_year": target_lolh,
        "added_perfect_mw": k_star,
        **at,
    }


def total_cost(cap, load, k_mw, cone_per_mw_year, voll_per_mwh) -> float:
    """CONE * K + VOLL * EUE(K), the objective the optimum minimizes."""
    eue = reliability_metrics(cap, load, added_perfect_mw=k_mw)["eue_mwh_per_year"]
    return cone_per_mw_year * k_mw + voll_per_mwh * eue


def implied_voll(cone_per_mw_year: float, lolh_hours_per_year: float) -> float:
    """VOLL at which a reliability standard would be economically optimal."""
    if lolh_hours_per_year <= 0:
        raise ValueError("lolh must be positive")
    return cone_per_mw_year / lolh_hours_per_year


def scarcity_hours_for_cost_recovery(
    fixed_cost_per_mw_year: float, scarcity_price_per_mwh: float, marginal_cost_per_mwh: float
) -> float:
    """Hours at the scarcity price a peaker needs to recover its fixed cost."""
    margin = scarcity_price_per_mwh - marginal_cost_per_mwh
    if margin <= 0:
        raise ValueError("scarcity price must exceed marginal cost")
    return fixed_cost_per_mw_year / margin


def per_mw_day(per_mw_year: float) -> float:
    return per_mw_year / DAYS_PER_YEAR


@dataclass(frozen=True)
class DemandCurve:
    """Stylized downward-sloping capacity demand curve (not PJM's parameters).

    Points are (quantity as a fraction of the reliability requirement,
    price as a multiple of net CONE). Price is flat at the first point's
    price below the first quantity and zero beyond the last.
    """

    points: tuple[tuple[float, float], ...] = ((0.95, 1.5), (1.00, 1.0), (1.05, 0.0))

    def price(self, quantity_mw: float, requirement_mw: float, net_cone_per_mw_day: float) -> float:
        x = quantity_mw / requirement_mw
        pts = self.points
        if x <= pts[0][0]:
            return pts[0][1] * net_cone_per_mw_day
        if x >= pts[-1][0]:
            return pts[-1][1] * net_cone_per_mw_day
        xs = [p[0] for p in pts]
        i = bisect_left(xs, x)
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        return (y0 + (y1 - y0) * (x - x0) / (x1 - x0)) * net_cone_per_mw_day


def clear_capacity_auction(
    offers: Sequence[tuple[str, float, float]],
    requirement_mw: float,
    net_cone_per_mw_day: float,
    curve: DemandCurve = DemandCurve(),
) -> dict[str, object]:
    """Clear (name, accredited MW, offer $/MW-day) offers against the demand curve.

    Returns the clearing price, cleared quantity and each offer's cleared MW.
    The demand curve is piecewise linear and decreasing; supply is a
    stepwise increasing stack. The intersection is found exactly.
    """
    stack = sorted(offers, key=lambda o: (o[2], o[0]))
    cleared: dict[str, float] = {name: 0.0 for name, _, _ in offers}
    q = 0.0
    for name, mw, price in stack:
        if mw <= 0:
            raise ValueError("offer MW must be positive")
        demand_price_here = curve.price(q, requirement_mw, net_cone_per_mw_day)
        if price > demand_price_here:
            # Demand curve has fallen below this offer before it starts: the
            # previous step sets quantity, price is the demand curve at q
            # (bounded below by the last cleared offer's price).
            return _result(curve.price(q, requirement_mw, net_cone_per_mw_day), q, cleared)
        demand_price_end = curve.price(q + mw, requirement_mw, net_cone_per_mw_day)
        if demand_price_end >= price:
            cleared[name] += mw
            q += mw
            continue
        # Demand price crosses this offer's price inside the step: partial clear.
        lo, hi = q, q + mw
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if curve.price(mid, requirement_mw, net_cone_per_mw_day) >= price:
                lo = mid
            else:
                hi = mid
        cleared[name] += lo - q
        return _result(price, lo, cleared)
    return _result(curve.price(q, requirement_mw, net_cone_per_mw_day), q, cleared)


def _result(price: float, quantity: float, cleared: dict[str, float]) -> dict[str, object]:
    return {"price_per_mw_day": price, "cleared_mw": quantity, "cleared_by_offer": cleared}


# ---------------------------------------------------------------------------
# Hand example (Problem Set 6, Problem 1)
# ---------------------------------------------------------------------------

HAND_UNITS = (Unit("G1", 100, 0.05), Unit("G2", 100, 0.05), Unit("G3", 50, 0.10))
HAND_LOADS_MW = (140.0, 180.0, 210.0, 240.0)


def hand_example() -> dict[str, object]:
    """Three-unit system and four load hours, small enough to do by hand."""
    table = capacity_outage_table(HAND_UNITS)
    cap = AvailableCapacity.from_units(HAND_UNITS)
    hours = [
        {"load_mw": L, "lolp": cap.prob_short(L), "expected_unserved_mwh": cap.expected_shortfall(L)}
        for L in HAND_LOADS_MW
    ]
    return {
        "outage_table": {k: p for k, p in enumerate(table) if p > 0},
        "ucap_mw": ucap_mw(HAND_UNITS),
        "hours": hours,
        "lolh_hours": sum(h["lolp"] for h in hours),
        "eue_mwh": sum(h["expected_unserved_mwh"] for h in hours),
    }


# ---------------------------------------------------------------------------
# Default case
# ---------------------------------------------------------------------------

CONE_PER_MW_YEAR = 120_000.0
EAS_PER_MW_YEAR = 40_000.0
VOLL_PER_MWH = 10_000.0
PEAKER_MC_PER_MWH = 80.0


def default_case(solar_tranches: int = 5, tranche_mw: float = 100.0) -> dict[str, object]:
    fleet = default_fleet()
    load = synthetic_load_profile()
    cap = AvailableCapacity.from_units(fleet)
    peak = max(load)
    base = reliability_metrics(cap, load)
    k_target = perfect_capacity_for_target(cap, load, 0.1)
    at_target = reliability_metrics(cap, load, added_perfect_mw=k_target)
    optimum = optimal_perfect_capacity(cap, load, CONE_PER_MW_YEAR, VOLL_PER_MWH)
    net_cone_year = CONE_PER_MW_YEAR - EAS_PER_MW_YEAR
    net_cone_day = per_mw_day(net_cone_year)

    one_large = [Unit("New-150", 150, 0.06)]
    five_small = [Unit(f"New-30-{i}", 30, 0.06) for i in range(1, 6)]
    accreditation = {
        "ucap_mw_each_option": ucap_mw(one_large),
        "one_150_elcc_mw": added_units_elcc_mw(fleet, load, one_large),
        "five_30_elcc_mw": added_units_elcc_mw(fleet, load, five_small),
    }

    requirement = ucap_mw(fleet) + k_target
    offers = [
        ("Baseload", ucap_mw(fleet[:3]), 40.0),
        ("Combined cycle", ucap_mw(fleet[3:10]), 90.0),
        ("Peakers", ucap_mw(fleet[10:]), 160.0),
        ("Demand response", 30.0, 180.0),
        ("New entry", 300.0, net_cone_day),
    ]
    no_entry = [o for o in offers if o[0] != "New entry"]
    auction = {
        "requirement_ucap_mw": requirement,
        "long_run_with_entry": clear_capacity_auction(offers, requirement, net_cone_day),
        "short_run_no_entry_with_dr": clear_capacity_auction(no_entry, requirement, net_cone_day),
        "short_run_no_entry_no_dr": clear_capacity_auction(
            [o for o in no_entry if o[0] != "Demand response"], requirement, net_cone_day
        ),
    }

    return {
        "hand_example": hand_example(),
        "fleet": {
            "units": len(fleet),
            "installed_mw": cap.total_mw,
            "ucap_mw": ucap_mw(fleet),
            "peak_load_mw": peak,
            "annual_energy_mwh": sum(load),
            "installed_reserve_margin_pct": 100.0 * (cap.total_mw / peak - 1.0),
            "ucap_reserve_margin_pct": 100.0 * (ucap_mw(fleet) / peak - 1.0),
        },
        "base": base,
        "target_0p1_days": {"added_perfect_mw": k_target, **at_target},
        "economic_optimum": {
            **optimum,
            "cost_change_vs_base_at_optimum": total_cost(cap, load, optimum["added_perfect_mw"], CONE_PER_MW_YEAR, VOLL_PER_MWH)
            - total_cost(cap, load, 0.0, CONE_PER_MW_YEAR, VOLL_PER_MWH),
            "cost_change_vs_base_at_target": total_cost(cap, load, k_target, CONE_PER_MW_YEAR, VOLL_PER_MWH)
            - total_cost(cap, load, 0.0, CONE_PER_MW_YEAR, VOLL_PER_MWH),
        },
        "implied_voll_at_target": implied_voll(CONE_PER_MW_YEAR, at_target["lolh_hours_per_year"]),
        "accreditation": accreditation,
        "solar_tranches_eue": solar_elcc_tranches(cap, load, tranche_mw, solar_tranches),
        "solar_tranches_lole_days": solar_elcc_tranches(cap, load, tranche_mw, solar_tranches, metric="lole_days_per_year"),
        "missing_money": {
            "cone_per_mw_year": CONE_PER_MW_YEAR,
            "eas_per_mw_year": EAS_PER_MW_YEAR,
            "net_cone_per_mw_year": net_cone_year,
            "net_cone_per_mw_day": net_cone_day,
            "scarcity_hours_at_voll": scarcity_hours_for_cost_recovery(CONE_PER_MW_YEAR, VOLL_PER_MWH, PEAKER_MC_PER_MWH),
        },
        "auction": auction,
    }


def _round(obj, digits: int = 6):
    if isinstance(obj, float):
        return round(obj, digits)
    if isinstance(obj, dict):
        return {k: _round(v, digits) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_round(v, digits) for v in obj]
    return obj


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", help="write results to this path")
    args = parser.parse_args()
    result = _round(default_case())
    text = json.dumps(result, indent=2)
    if args.output_json:
        with open(args.output_json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
