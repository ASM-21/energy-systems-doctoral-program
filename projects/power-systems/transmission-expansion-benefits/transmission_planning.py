"""Two-zone transmission expansion benefits and cost allocation teaching model.

Synthetic and standard-library only. Two zones (West exports, East imports)
are joined by one tie with a transfer limit. Each operating block clears
by least-cost dispatch subject to the limit, with load inelastic and any
load that cannot be served valued at VOLL. The model compares the
existing tie with an upgraded one and splits the change in surplus among
load, generators and the transmission owner (congestion rent), then
applies several cost allocation rules to the upgrade's annual revenue
requirement.

It omits loop flow, losses, contingencies (N-1), reactive power,
unit commitment, multi-year build-out, fuel and policy uncertainty
beyond the listed scenarios, and any actual RTO planning criteria.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import dataclass, field, replace
from typing import Sequence

ZONES = ("West", "East")


@dataclass(frozen=True)
class Offer:
    name: str
    zone: str
    mw: float
    cost: float  # $/MWh

    def validate(self) -> None:
        if self.zone not in ZONES:
            raise ValueError(f"{self.name}: unknown zone {self.zone}")
        if self.mw < 0:
            raise ValueError(f"{self.name}: mw must be nonnegative")


@dataclass(frozen=True)
class Block:
    name: str
    hours: float
    load: dict  # zone -> MW
    available: dict = field(default_factory=dict)  # offer name -> MW available (default: offer.mw)

    def validate(self) -> None:
        if self.hours <= 0:
            raise ValueError(f"{self.name}: hours must be positive")
        for z in ZONES:
            if self.load.get(z, 0.0) < 0:
                raise ValueError(f"{self.name}: load must be nonnegative")


def _stack(offers: Sequence[Offer], block: Block, zone: str | None = None) -> list[tuple[float, str, float, str]]:
    rows = []
    for o in offers:
        o.validate()
        if zone is not None and o.zone != zone:
            continue
        mw = min(o.mw, block.available.get(o.name, o.mw))
        if mw > 0:
            rows.append((o.cost, o.name, mw, o.zone))
    rows.sort()
    return rows


def _fill(stack, demand: float, shortage_price: float):
    """Merit-order fill: dispatch by offer, marginal price, unserved MW."""
    dispatch: dict[str, float] = {}
    remaining = demand
    price = 0.0
    for cost, name, mw, _zone in stack:
        if remaining <= 1e-12:
            break
        take = min(mw, remaining)
        dispatch[name] = take
        remaining -= take
        price = cost
        if remaining <= 1e-12 and take < mw:
            break
    if remaining > 1e-9:
        return dispatch, shortage_price, remaining
    # If the last unit used ran at exactly its full capacity, the price is
    # still that unit's cost (the next MW would come from the next offer,
    # but load is inelastic, so the convention is the last unit's cost).
    return dispatch, price, 0.0


def clear_block(
    offers: Sequence[Offer],
    block: Block,
    limit_mw: float,
    voll: float = 10_000.0,
    shortage_price: float = 2_000.0,
) -> dict:
    """Least-cost two-zone dispatch with a West->East (or reverse) transfer limit.

    A zone that cannot serve its load is priced at `shortage_price` (an
    administrative cap, used for settlement) while the unserved energy is
    valued at `voll` (used for the societal outage cost).
    """
    block.validate()
    if shortage_price > voll:
        raise ValueError("shortage_price should not exceed voll")
    if limit_mw < 0:
        raise ValueError("limit_mw must be nonnegative")
    lw, le = block.load.get("West", 0.0), block.load.get("East", 0.0)
    # Unconstrained single-market clearing.
    disp, price, unserved = _fill(_stack(offers, block), lw + le, shortage_price)
    gen_w = sum(mw for name, mw in disp.items() if _zone_of(offers, name) == "West")
    flow = gen_w - lw  # positive = West exports to East
    if abs(flow) <= limit_mw + 1e-9 and unserved == 0.0:
        prices = {"West": price, "East": price}
        dispatch = disp
        unserved_z = {"West": 0.0, "East": 0.0}
    else:
        # Constrained: fix the flow at the limit in the direction it wanted.
        direction = 1.0 if flow > 0 else -1.0
        if unserved > 0 and abs(flow) <= limit_mw:
            # Shortage with an unconstrained tie: whole system is short.
            direction = 1.0 if flow >= 0 else -1.0
        f = direction * min(limit_mw, abs(flow)) if unserved == 0 else direction * limit_mw
        dispatch, prices, unserved_z = {}, {}, {}
        # Exporter serves own load plus export; importer serves own load minus import.
        for zone, demand in (("West", lw + f), ("East", le - f)):
            d, p, u = _fill(_stack(offers, block, zone), max(demand, 0.0), shortage_price)
            dispatch.update(d)
            prices[zone] = p
            unserved_z[zone] = u
        # If the exporter could not supply its full export, re-solve with the
        # feasible flow (exporter at full output).
        exporter = "West" if f > 0 else "East"
        if unserved_z[exporter] > 0:
            cap = sum(mw for _c, _n, mw, _z in _stack(offers, block, exporter))
            own = lw if exporter == "West" else le
            f = direction * max(0.0, min(limit_mw, cap - own))
            dispatch, prices, unserved_z = {}, {}, {}
            for zone, demand in (("West", lw + f), ("East", le - f)):
                d, p, u = _fill(_stack(offers, block, zone), max(demand, 0.0), shortage_price)
                dispatch.update(d)
                prices[zone] = p
                unserved_z[zone] = u
        flow = f
    cost = sum(mw * _cost_of(offers, name) for name, mw in dispatch.items())
    unserved_total = sum(unserved_z.values())
    return {
        "block": block.name,
        "hours": block.hours,
        "flow_west_to_east_mw": flow,
        "prices": prices,
        "dispatch": dispatch,
        "unserved_mw": unserved_z,
        "production_cost_per_hour": cost,
        "outage_cost_per_hour": voll * unserved_total,
    }


def _zone_of(offers, name):
    return next(o.zone for o in offers if o.name == name)


def _cost_of(offers, name):
    return next(o.cost for o in offers if o.name == name)


def settle(offers: Sequence[Offer], block: Block, cleared: dict) -> dict:
    """Hourly settlement by zone: load payments, generator rents, congestion rent.

    Unserved load is not billed. Load payments use served load at the zone
    price; generators are paid the zone price; congestion rent is the price
    difference times the flow.
    """
    p = cleared["prices"]
    served = {z: block.load.get(z, 0.0) - cleared["unserved_mw"][z] for z in ZONES}
    load_payment = {z: served[z] * p[z] for z in ZONES}
    gen_rent = {z: 0.0 for z in ZONES}
    for name, mw in cleared["dispatch"].items():
        z = _zone_of(offers, name)
        gen_rent[z] += mw * (p[z] - _cost_of(offers, name))
    f = cleared["flow_west_to_east_mw"]
    congestion_rent = f * (p["East"] - p["West"])
    return {"load_payment": load_payment, "generator_rent": gen_rent, "congestion_rent": congestion_rent}


def annual_outcomes(offers, blocks, limit_mw, voll=10_000.0, shortage_price=2_000.0) -> dict:
    """Annual totals over blocks (dollars per year, MWh per year)."""
    tot = {
        "production_cost": 0.0,
        "outage_cost": 0.0,
        "unserved_mwh": 0.0,
        "load_payment": {z: 0.0 for z in ZONES},
        "generator_rent": {z: 0.0 for z in ZONES},
        "congestion_rent": 0.0,
        "energy_mwh": {z: 0.0 for z in ZONES},
        "congested_hours": 0.0,
        "blocks": [],
    }
    for b in blocks:
        c = clear_block(offers, b, limit_mw, voll, shortage_price)
        s = settle(offers, b, c)
        h = b.hours
        tot["production_cost"] += h * c["production_cost_per_hour"]
        tot["outage_cost"] += h * c["outage_cost_per_hour"]
        tot["unserved_mwh"] += h * sum(c["unserved_mw"].values())
        for z in ZONES:
            tot["load_payment"][z] += h * s["load_payment"][z]
            tot["generator_rent"][z] += h * s["generator_rent"][z]
            tot["energy_mwh"][z] += h * b.load.get(z, 0.0)
        tot["congestion_rent"] += h * s["congestion_rent"]
        if abs(c["prices"]["East"] - c["prices"]["West"]) > 1e-9:
            tot["congested_hours"] += h
        tot["blocks"].append({
            "block": b.name,
            "hours": h,
            "flow_mw": c["flow_west_to_east_mw"],
            "price_west": c["prices"]["West"],
            "price_east": c["prices"]["East"],
            "unserved_mw": sum(c["unserved_mw"].values()),
        })
    return tot


def benefits(before: dict, after: dict) -> dict:
    """Change in annual surplus from the upgrade, by party.

    Societal benefit = reduction in production cost plus outage cost.
    With inelastic load it equals the sum of load-payment savings, the
    change in generator rents, the change in congestion rent and the
    avoided outage cost (newly served load valued at VOLL). Load surplus
    is VOLL x served load minus payments, so its change is the
    load-payment saving plus the avoided outage cost.
    """
    societal = (before["production_cost"] + before["outage_cost"]) - (after["production_cost"] + after["outage_cost"])
    load_savings = {z: before["load_payment"][z] - after["load_payment"][z] for z in ZONES}
    rent_change = {z: after["generator_rent"][z] - before["generator_rent"][z] for z in ZONES}
    return {
        "societal": societal,
        "production_cost_savings": before["production_cost"] - after["production_cost"],
        "avoided_outage_cost": before["outage_cost"] - after["outage_cost"],
        "load_payment_savings": load_savings,
        "generator_rent_change": rent_change,
        "congestion_rent_change": after["congestion_rent"] - before["congestion_rent"],
    }


def allocate(revenue_requirement: float, shares: dict) -> dict:
    total = sum(shares.values())
    if total <= 0:
        raise ValueError("allocation shares must sum to a positive number")
    return {z: revenue_requirement * shares[z] / total for z in shares}


def allocations(revenue_requirement: float, before: dict, after: dict, ben: dict, flow_share_east: float) -> dict:
    """Four allocation rules for the upgrade's annual revenue requirement."""
    energy = before["energy_mwh"]
    beneficiary = {z: max(0.0, ben["load_payment_savings"][z]) for z in ZONES}
    flow_based = {"West": 1.0 - flow_share_east, "East": flow_share_east}
    load_ratio = allocate(revenue_requirement, energy)
    flow = allocate(revenue_requirement, flow_based)
    hybrid = {z: 0.5 * load_ratio[z] + 0.5 * flow[z] for z in ZONES}
    return {
        "load_ratio_share": load_ratio,
        "beneficiary_pays_load_savings": allocate(revenue_requirement, beneficiary) if sum(beneficiary.values()) > 0 else {z: 0.0 for z in ZONES},
        "flow_based": flow,
        "hybrid_50_50": hybrid,
    }


def net_position(ben: dict, alloc: dict) -> dict:
    """Load-payment savings in each zone minus its allocated charge."""
    return {z: ben["load_payment_savings"][z] - alloc[z] for z in ZONES}


# ---------------------------------------------------------------------------
# Default case
# ---------------------------------------------------------------------------

EXISTING_LIMIT_MW = 300.0
UPGRADED_LIMIT_MW = 600.0
UPGRADE_REVENUE_REQUIREMENT = 35_000_000.0  # $/year, annualized capital plus O&M
VOLL = 10_000.0
SHORTAGE_PRICE = 2_000.0


def default_offers(gas_multiplier: float = 1.0) -> list[Offer]:
    g = gas_multiplier
    return [
        Offer("West wind", "West", 600.0, 0.0),
        Offer("West coal", "West", 500.0, 25.0),
        Offer("West CT", "West", 100.0, 70.0 * g),
        Offer("East CC", "East", 900.0, 40.0 * g),
        Offer("East steam", "East", 400.0, 55.0 * g),
        Offer("East CT", "East", 300.0, 90.0 * g),
    ]


def default_blocks(wind_scale: float = 1.0, load_growth: float = 1.0) -> list[Block]:
    def b(name, hours, lw, le, wind):
        return Block(name, hours, {"West": lw * load_growth, "East": le * load_growth},
                     {"West wind": min(600.0, wind * wind_scale)})
    return [
        b("Stress", 12, 320, 1950, 120),
        b("Peak", 1488, 300, 1650, 220),
        b("Shoulder", 3650, 250, 1250, 320),
        b("Off-peak", 3610, 200, 850, 400),
    ]


SCENARIOS = {
    "Base": {"gas_multiplier": 1.0, "wind_scale": 1.0, "load_growth": 1.0},
    "Low gas": {"gas_multiplier": 0.7, "wind_scale": 1.0, "load_growth": 1.0},
    "High gas": {"gas_multiplier": 1.4, "wind_scale": 1.0, "load_growth": 1.0},
    "Wind growth": {"gas_multiplier": 1.0, "wind_scale": 1.5, "load_growth": 1.0},
    "Load growth": {"gas_multiplier": 1.0, "wind_scale": 1.0, "load_growth": 1.06},
}


def scenario_case(gas_multiplier=1.0, wind_scale=1.0, load_growth=1.0) -> dict:
    offers = default_offers(gas_multiplier)
    blocks = default_blocks(wind_scale, load_growth)
    before = annual_outcomes(offers, blocks, EXISTING_LIMIT_MW, VOLL, SHORTAGE_PRICE)
    after = annual_outcomes(offers, blocks, UPGRADED_LIMIT_MW, VOLL, SHORTAGE_PRICE)
    ben = benefits(before, after)
    return {"before": before, "after": after, "benefits": ben,
            "benefit_cost_ratio": ben["societal"] / UPGRADE_REVENUE_REQUIREMENT}


def default_case() -> dict:
    base = scenario_case(**SCENARIOS["Base"])
    # Flow-based share: the upgrade's added flow all serves East load in
    # this radial two-zone system, so a flow-based method assigns it all
    # to East. Kept explicit so the problem set can vary it.
    alloc = allocations(UPGRADE_REVENUE_REQUIREMENT, base["before"], base["after"], base["benefits"], flow_share_east=1.0)
    scenarios = {}
    for name, kw in SCENARIOS.items():
        sc = scenario_case(**kw)
        scenarios[name] = {
            "societal_benefit": sc["benefits"]["societal"],
            "production_cost_savings": sc["benefits"]["production_cost_savings"],
            "avoided_outage_cost": sc["benefits"]["avoided_outage_cost"],
            "benefit_cost_ratio": sc["benefit_cost_ratio"],
            "east_load_savings": sc["benefits"]["load_payment_savings"]["East"],
            "west_load_savings": sc["benefits"]["load_payment_savings"]["West"],
        }
    return {
        "inputs": {
            "existing_limit_mw": EXISTING_LIMIT_MW,
            "upgraded_limit_mw": UPGRADED_LIMIT_MW,
            "upgrade_revenue_requirement": UPGRADE_REVENUE_REQUIREMENT,
            "voll": VOLL,
            "shortage_price": SHORTAGE_PRICE,
        },
        "base_before_blocks": base["before"]["blocks"],
        "base_after_blocks": base["after"]["blocks"],
        "base_benefits": base["benefits"],
        "base_benefit_cost_ratio": base["benefit_cost_ratio"],
        "congested_hours_before": base["before"]["congested_hours"],
        "congested_hours_after": base["after"]["congested_hours"],
        "congestion_rent_before": base["before"]["congestion_rent"],
        "allocations": alloc,
        "net_positions": {k: net_position(base["benefits"], v) for k, v in alloc.items()},
        "scenarios": scenarios,
    }


def _round(obj, digits: int = 3):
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
    text = json.dumps(_round(default_case()), indent=2)
    if args.output_json:
        with open(args.output_json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
