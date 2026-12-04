"""Market power screens, withholding incentives, and Cournot benchmarks.

Teaching model for Y2-04 Problem Set 5. Everything here is synthetic: a
single-node uniform-price market with a stepwise supply stack and inelastic
demand, plus a linear-demand Cournot oligopoly. Nothing in this module
represents an actual RTO's clearing engine, mitigation rule, or reference
level methodology.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field

import numpy as np


@dataclass(frozen=True)
class Unit:
    name: str
    owner: str
    marginal_cost: float  # USD/MWh
    capacity_mw: float


@dataclass
class Clearing:
    price: float
    demand_mw: float
    served_mw: float
    shortfall_mw: float
    dispatch: dict[str, float] = field(default_factory=dict)
    marginal_unit: str | None = None

    def owner_output(self, units: list[Unit]) -> dict[str, float]:
        out: dict[str, float] = {}
        for unit in units:
            out[unit.owner] = out.get(unit.owner, 0.0) + self.dispatch.get(unit.name, 0.0)
        return out

    def owner_profit(self, units: list[Unit]) -> dict[str, float]:
        """Short-run operating profit (inframarginal rent) by owner.

        Profit is (price - marginal cost) x output. Fixed costs, startup
        costs, contracts, and side payments are excluded.
        """
        profit: dict[str, float] = {}
        for unit in units:
            q = self.dispatch.get(unit.name, 0.0)
            profit[unit.owner] = profit.get(unit.owner, 0.0) + (self.price - unit.marginal_cost) * q
        return profit


# Synthetic five-owner fleet: 5,000 MW total.
DEFAULT_UNITS: list[Unit] = [
    Unit("A1", "A", 20.0, 1000.0),
    Unit("B1", "B", 25.0, 800.0),
    Unit("C1", "C", 30.0, 900.0),
    Unit("A2", "A", 35.0, 500.0),
    Unit("D1", "D", 40.0, 600.0),
    Unit("B2", "B", 45.0, 400.0),
    Unit("E1", "E", 60.0, 500.0),
    Unit("A3", "A", 90.0, 300.0),
]
PEAK_DEMAND_MW = 4000.0
SHOULDER_DEMAND_MW = 3000.0
OFFER_CAP = 1000.0  # USD/MWh


def clear_market(
    units: list[Unit],
    demand_mw: float,
    offers: dict[str, float] | None = None,
    withheld: set[str] | None = None,
    offer_cap: float = OFFER_CAP,
) -> Clearing:
    """Clear a uniform-price market against inelastic demand.

    Units are dispatched in ascending offer order (ties broken by marginal
    cost, then by list order). The price is the offer of the last unit
    dispatched. Offers above the cap are rejected. If supply is short, the
    price is set at the cap and the shortfall is reported.
    """
    if demand_mw < 0:
        raise ValueError("demand must be nonnegative")
    offers = dict(offers or {})
    withheld = set(withheld or set())
    for name, price in offers.items():
        if price > offer_cap:
            raise ValueError(f"offer for {name} exceeds the offer cap")
    order = sorted(
        (u for u in units if u.name not in withheld),
        key=lambda u: (offers.get(u.name, u.marginal_cost), u.marginal_cost, units.index(u)),
    )
    remaining = demand_mw
    dispatch: dict[str, float] = {u.name: 0.0 for u in units}
    price = 0.0
    marginal = None
    for unit in order:
        if remaining <= 1e-9:
            break
        q = min(unit.capacity_mw, remaining)
        dispatch[unit.name] = q
        remaining -= q
        price = offers.get(unit.name, unit.marginal_cost)
        marginal = unit.name
    shortfall = max(remaining, 0.0)
    if shortfall > 1e-9:
        price = offer_cap
        marginal = None
    return Clearing(
        price=price,
        demand_mw=demand_mw,
        served_mw=demand_mw - shortfall,
        shortfall_mw=shortfall,
        dispatch=dispatch,
        marginal_unit=marginal,
    )


# ---------------------------------------------------------------------------
# Structural screens
# ---------------------------------------------------------------------------

def owner_capacity(units: list[Unit]) -> dict[str, float]:
    cap: dict[str, float] = {}
    for unit in units:
        cap[unit.owner] = cap.get(unit.owner, 0.0) + unit.capacity_mw
    return cap


def hhi(quantities: dict[str, float]) -> float:
    """Herfindahl-Hirschman index on the 0-10,000 scale."""
    total = sum(quantities.values())
    if total <= 0:
        raise ValueError("total quantity must be positive")
    return sum((100.0 * q / total) ** 2 for q in quantities.values())


def residual_supply_index(units: list[Unit], demand_mw: float) -> dict[str, float]:
    """RSI_i = (total capacity - capacity of owner i) / demand."""
    if demand_mw <= 0:
        raise ValueError("demand must be positive")
    caps = owner_capacity(units)
    total = sum(caps.values())
    return {owner: (total - cap) / demand_mw for owner, cap in caps.items()}


def pivotal_owners(units: list[Unit], demand_mw: float) -> list[str]:
    """Owners without whom the remaining capacity cannot meet demand."""
    return sorted(o for o, rsi in residual_supply_index(units, demand_mw).items() if rsi < 1.0)


def jointly_pivotal(units: list[Unit], demand_mw: float, k: int) -> bool:
    """Whether the k largest owners together are pivotal.

    This is a generic k-supplier screen. Actual RTO tests (for example a
    three-pivotal-supplier test applied to a constrained area) define the
    relevant supply, demand and supplier grouping in tariff and manual
    language that must be read directly.
    """
    if k < 1:
        raise ValueError("k must be at least 1")
    caps = sorted(owner_capacity(units).values(), reverse=True)
    total = sum(caps)
    return total - sum(caps[:k]) < demand_mw


def cost_based_mitigation(
    units: list[Unit],
    demand_mw: float,
    offers: dict[str, float],
    offer_cap: float = OFFER_CAP,
) -> Clearing:
    """Replace the offers of pivotal owners with marginal cost, then clear.

    A structural (pivotal-supplier) trigger with cost-based reference
    levels. Real mitigation uses market-specific reference levels, adders,
    and conduct/impact logic.
    """
    pivotal = set(pivotal_owners(units, demand_mw))
    mitigated = {
        name: price
        for name, price in offers.items()
        if next(u for u in units if u.name == name).owner not in pivotal
    }
    return clear_market(units, demand_mw, offers=mitigated, offer_cap=offer_cap)


def withholding_scenarios(units: list[Unit] = DEFAULT_UNITS, owner: str = "A") -> dict:
    """The Problem Set 5 withholding cases for one owner."""
    own = [u.name for u in units if u.owner == owner]
    results = {}
    for label, demand in (("peak", PEAK_DEMAND_MW), ("shoulder", SHOULDER_DEMAND_MW)):
        competitive = clear_market(units, demand)
        physical = clear_market(units, demand, withheld={"A2"})
        economic = clear_market(units, demand, offers={"A2": 59.0})
        at_cap = clear_market(units, demand, offers={name: OFFER_CAP for name in own})
        mitigated = cost_based_mitigation(units, demand, {name: OFFER_CAP for name in own})
        results[label] = {
            "demand_mw": demand,
            "cases": {
                name: {
                    "price": c.price,
                    "marginal_unit": c.marginal_unit,
                    "owner_profit": c.owner_profit(units)[owner],
                    "owner_output_mw": c.owner_output(units)[owner],
                }
                for name, c in (
                    ("competitive", competitive),
                    ("withhold_A2", physical),
                    ("offer_A2_at_59", economic),
                    ("all_A_at_cap", at_cap),
                    ("all_A_at_cap_mitigated", mitigated),
                )
            },
        }
    return results


# ---------------------------------------------------------------------------
# Cournot oligopoly with linear inverse demand P = a - b Q
# ---------------------------------------------------------------------------

def cournot(a: float, b: float, costs: list[float], forwards: list[float] | None = None) -> dict:
    """Interior Cournot-Nash equilibrium with constant marginal costs.

    Firm i has sold F_i MW forward at a fixed price, so only its uncontracted
    output (q_i - F_i) is exposed to the spot price. Its first-order condition
    is a - b Q - b (q_i - F_i) - c_i = 0 for every firm, solved as a
    linear system. Raises if any quantity or the price is not positive,
    because the interior formula is then invalid.
    """
    if a <= 0 or b <= 0:
        raise ValueError("a and b must be positive")
    n = len(costs)
    if n == 0:
        raise ValueError("need at least one firm")
    f = np.zeros(n) if forwards is None else np.asarray(forwards, dtype=float)
    if f.shape != (n,):
        raise ValueError("forwards must match the number of firms")
    matrix = b * (np.ones((n, n)) + np.eye(n))
    rhs = a - np.asarray(costs, dtype=float) + b * f
    q = np.linalg.solve(matrix, rhs)
    total = float(q.sum())
    price = a - b * total
    if np.any(q <= 0) or price <= 0:
        raise ValueError("interior Cournot equilibrium does not exist for these inputs")
    shares = q / total
    elasticity = (1.0 / b) * price / total  # absolute value of dQ/dP * P/Q
    lerner = (price - np.asarray(costs)) / price
    return {
        "quantities_mw": q.tolist(),
        "total_mw": total,
        "price": price,
        "shares": shares.tolist(),
        "elasticity": elasticity,
        "lerner": lerner.tolist(),
        "hhi": float(np.sum((100 * shares) ** 2)),
        "spot_profit": ((price - np.asarray(costs)) * q).tolist(),
    }


def cournot_welfare(a: float, b: float, costs: list[float]) -> dict:
    """Welfare comparison of Cournot against the efficient outcome.

    The efficient benchmark serves demand at the lowest marginal cost with no
    capacity limits, so price equals min(costs).
    """
    eq = cournot(a, b, costs)
    c = np.asarray(costs)
    q = np.asarray(eq["quantities_mw"])
    p = eq["price"]
    cs = 0.5 * (a - p) * eq["total_mw"]
    ps = float(np.sum((p - c) * q))
    c_min = float(c.min())
    q_eff = (a - c_min) / b
    total_eff = 0.5 * (a - c_min) * q_eff
    production_loss = float(np.sum((c - c_min) * q))
    allocative_loss = 0.5 * (p - c_min) * (q_eff - eq["total_mw"])
    return {
        "consumer_surplus": cs,
        "producer_surplus": ps,
        "total_surplus": cs + ps,
        "efficient_quantity_mw": q_eff,
        "efficient_total_surplus": total_eff,
        "deadweight_loss": total_eff - (cs + ps),
        "production_inefficiency": production_loss,
        "allocative_loss": allocative_loss,
    }


COURNOT_A = 100.0
COURNOT_B = 0.01
COURNOT_COSTS = [10.0, 25.0]
COURNOT_FORWARDS = [1500.0, 0.0]


def summary() -> dict:
    units = DEFAULT_UNITS
    competitive_peak = clear_market(units, PEAK_DEMAND_MW)
    return {
        "structure": {
            "owner_capacity_mw": owner_capacity(units),
            "capacity_hhi": hhi(owner_capacity(units)),
            "peak_dispatch_hhi": hhi({k: v for k, v in competitive_peak.owner_output(units).items() if v > 0}),
            "rsi_peak": residual_supply_index(units, PEAK_DEMAND_MW),
            "rsi_shoulder": residual_supply_index(units, SHOULDER_DEMAND_MW),
            "pivotal_peak": pivotal_owners(units, PEAK_DEMAND_MW),
            "pivotal_shoulder": pivotal_owners(units, SHOULDER_DEMAND_MW),
            "two_largest_jointly_pivotal_shoulder": jointly_pivotal(units, SHOULDER_DEMAND_MW, 2),
        },
        "withholding_owner_A": withholding_scenarios(units, "A"),
        "cournot": cournot(COURNOT_A, COURNOT_B, COURNOT_COSTS),
        "cournot_welfare": cournot_welfare(COURNOT_A, COURNOT_B, COURNOT_COSTS),
        "cournot_with_forward": cournot(COURNOT_A, COURNOT_B, COURNOT_COSTS, COURNOT_FORWARDS),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", help="write the full summary to this path")
    args = parser.parse_args()
    result = summary()
    s = result["structure"]
    print(f"Capacity HHI: {s['capacity_hhi']:.0f}; peak dispatch HHI: {s['peak_dispatch_hhi']:.1f}")
    print("RSI at peak:", {k: round(v, 3) for k, v in s["rsi_peak"].items()})
    print("Pivotal at peak:", s["pivotal_peak"], "| at shoulder:", s["pivotal_shoulder"])
    for label, block in result["withholding_owner_A"].items():
        print(f"\n{label} ({block['demand_mw']:.0f} MW)")
        for name, case in block["cases"].items():
            print(f"  {name:<24} price {case['price']:>7.2f}  A profit {case['owner_profit']:>11,.0f}")
    c = result["cournot"]
    print(f"\nCournot: q = {[round(x, 1) for x in c['quantities_mw']]}, P = {c['price']:.2f}, "
          f"Lerner = {[round(x, 4) for x in c['lerner']]}")
    w = result["cournot_welfare"]
    print(f"Deadweight loss {w['deadweight_loss']:,.0f} = production {w['production_inefficiency']:,.0f}"
          f" + allocative {w['allocative_loss']:,.0f}")
    fwd = result["cournot_with_forward"]
    print(f"With firm 1 forward of 1,500 MW: P = {fwd['price']:.2f}, q = {[round(x, 1) for x in fwd['quantities_mw']]}")
    if args.output_json:
        with open(args.output_json, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2)


if __name__ == "__main__":
    main()
