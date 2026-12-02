"""Market-design extensions of the Y1-02 single-node economic-dispatch LP.

One linear clearing model is built up one feature at a time:

0. the baseline single-hour merit-order LP (checked against the
   merit-order-dispatch lab, which stays the verified benchmark);
1. a carbon-price sweep: merit-order switching prices and price pass-through;
2. price-responsive demand bids in the clearing, and how the demand-response
   compensation rule changes what clears;
3. scarcity pricing: an operating-reserve demand curve (ORDC) co-optimized with
   energy over representative days, and the revenue each design leaves for
   generators to recover fixed cost (energy-only, ancillary, capacity);
4. storage dispatched inside the clearing versus a price-taker estimate;
5. a two-zone transfer limit, so carbon pass-through and congestion rent become
   locational.

Everything is a synthetic, convex, perfectly competitive teaching model. It is
not a production-cost model, a settlement engine, or a model of any real RTO.

Sign conventions
----------------
* All costs are in USD; quantities in MW for one-hour intervals (so MW = MWh).
* The clearing minimizes (as-bid production cost + carbon payment + value of
  lost load on shed demand - value of served flexible demand - value of
  reserve held). Minimizing that is maximizing modeled social welfare.
* The energy price at a zone is d(objective)/d(fixed load at that zone): the
  equality-constraint marginal HiGHS reports. It is positive when more load
  costs more.
* The reserve price is -d(objective)/d(reserve supply), reported as a
  nonnegative USD/MW-h number.
* Interzonal flow is positive from the first zone listed to the second.
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
TOL = 1e-6


# --------------------------------------------------------------------------
# Inputs
# --------------------------------------------------------------------------
def load_fleet(path: str | Path = DATA / "fleet.csv") -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    units = [{
        "name": r["name"],
        "zone": r.get("zone", "system") or "system",
        "marginal_cost": float(r["marginal_cost_usd_per_mwh"]),
        "capacity": float(r["capacity_mw"]),
        "emissions_rate": float(r["emissions_tco2_per_mwh"]),
        "fixed_cost": float(r.get("fixed_cost_usd_per_mw_year") or 0.0),
    } for r in rows]
    _validate_units(units)
    return units


def load_day_types(path: str | Path = DATA / "day_types.csv") -> dict[str, dict]:
    """Return {day_type: {"weight_days": w, "load_mw": array(24)}} in file order."""
    days: dict[str, dict] = {}
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            d = days.setdefault(r["day_type"], {"weight_days": float(r["weight_days"]),
                                                "hours": [], "load": []})
            d["hours"].append(int(r["hour"]))
            d["load"].append(float(r["load_mw"]))
    out = {}
    for name, d in days.items():
        order = np.argsort(d["hours"])
        if list(np.array(d["hours"])[order]) != list(range(len(order))):
            raise ValueError(f"Day type {name} must have consecutive hours from 0.")
        out[name] = {"weight_days": d["weight_days"], "load_mw": np.array(d["load"])[order]}
    return out


def load_demand_bids(path: str | Path = DATA / "demand_bids.csv") -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        bids = [{"name": r["block"], "mw": float(r["mw"]),
                 "value": float(r["value_usd_per_mwh"])} for r in csv.DictReader(fh)]
    if any(b["mw"] < 0 for b in bids):
        raise ValueError("Demand-bid quantities must be nonnegative.")
    return bids


def load_parameters(path: str | Path = DATA / "parameters.json") -> dict:
    with open(path, encoding="utf-8") as fh:
        return {k: v for k, v in json.load(fh).items() if not k.startswith("_")}


def _validate_units(units: Sequence[dict]) -> None:
    if not units:
        raise ValueError("At least one generator is required.")
    for u in units:
        if u["capacity"] < 0 or u["marginal_cost"] < 0 or u["emissions_rate"] < 0:
            raise ValueError(f"{u['name']}: capacity, cost and emissions must be nonnegative.")


# --------------------------------------------------------------------------
# ORDC
# --------------------------------------------------------------------------
def ordc_segments(voll: float, mean_loss_mw: float, std_loss_mw: float,
                  segment_mw: float, max_reserve_mw: float,
                  reference_energy_price: float = 0.0) -> list[dict]:
    """Stepwise operating-reserve demand curve.

    The value of the k-th reserve MW block is (VOLL - lambda_ref) * LOLP(x_k),
    where x_k is the block midpoint and LOLP(x) = P(loss > x) for a
    Normal(mean, std) loss of supply over the reserve horizon. Holding the
    marginal MW back as reserve avoids shedding a MW (worth VOLL) with
    probability LOLP(x); if it is deployed it then produces energy that costs
    lambda_ref, so its expected net value is (VOLL - lambda_ref) * LOLP. This
    is the Hogan form used in ERCOT, where lambda is the system energy price.
    In a linear clearing lambda is endogenous, so a fixed reference (here the
    highest energy offer) stands in for it; with it the energy price
    lambda_ref + reserve price cannot exceed VOLL. Values decrease with x, so
    the LP fills blocks in order.
    """
    if min(voll, std_loss_mw, segment_mw, max_reserve_mw) <= 0:
        raise ValueError("ORDC parameters must be positive.")
    if not 0 <= reference_energy_price < voll:
        raise ValueError("The reference energy price must be in [0, VOLL).")
    n = int(round(max_reserve_mw / segment_mw))
    segs = []
    for k in range(n):
        mid = (k + 0.5) * segment_mw
        lolp = 0.5 * math.erfc((mid - mean_loss_mw) / (std_loss_mw * math.sqrt(2.0)))
        segs.append({"mw": segment_mw, "value": (voll - reference_energy_price) * lolp,
                     "lolp": lolp, "from_mw": k * segment_mw})
    return segs


def fixed_requirement_segments(requirement_mw: float, penalty: float) -> list[dict]:
    """A vertical requirement with a flat shortage penalty is a one-block curve."""
    return [{"mw": requirement_mw, "value": penalty, "lolp": None, "from_mw": 0.0}]


# --------------------------------------------------------------------------
# General clearing LP
# --------------------------------------------------------------------------
class _Vars:
    def __init__(self) -> None:
        self.lb: list[float] = []
        self.ub: list[float] = []
        self.c: list[float] = []

    def add(self, lb: float, ub: float, cost: float) -> int:
        self.lb.append(lb)
        self.ub.append(ub)
        self.c.append(cost)
        return len(self.c) - 1


def clear_market(
    units: Sequence[dict],
    load_mw: Sequence[float] | dict,
    *,
    carbon_price: float = 0.0,
    shed_price: float = 5000.0,
    reserve_segments: Sequence[dict] | None = None,
    demand_bids: Sequence[dict] | None = None,
    demand_bid_zone: str | None = None,
    storage: dict | None = None,
    fixed_storage: tuple[Sequence[float], Sequence[float]] | None = None,
    line_limit_mw: float | None = None,
) -> dict:
    """Clear T consecutive hours.

    load_mw is a length-T sequence (single zone) or, when line_limit_mw is set,
    a dict {zone: length-T sequence} with exactly the two zones named in the
    fleet. shed_price is the price at which fixed load is involuntarily
    curtailed: VOLL, or an administrative offer cap. demand_bids are flexible
    blocks bid at value v (served if price <= v), the same in every hour.
    storage = {power_mw, energy_mwh, eta_charge, eta_discharge[, zone]}; its
    state of charge starts and ends empty, so it cannot import energy from
    outside the horizon. fixed_storage pins (charge, discharge) to a schedule.
    """
    units = list(units)
    _validate_units(units)
    if carbon_price < 0:
        raise ValueError("Carbon price must be nonnegative.")
    if shed_price <= 0:
        raise ValueError("Shed price must be positive.")

    if line_limit_mw is None:
        zones = ["system"]
        loads = {"system": np.atleast_1d(np.asarray(load_mw, dtype=float))}
        unit_zone = ["system"] * len(units)
    else:
        if line_limit_mw < 0:
            raise ValueError("Line limit must be nonnegative.")
        zones = list(dict.fromkeys(u["zone"] for u in units))
        if len(zones) != 2 or not isinstance(load_mw, dict) or set(load_mw) != set(zones):
            raise ValueError("Two-zone clearing needs a fleet in two zones and a load per zone.")
        loads = {z: np.atleast_1d(np.asarray(load_mw[z], dtype=float)) for z in zones}
        unit_zone = [u["zone"] for u in units]
    T = len(next(iter(loads.values())))
    if any(len(v) != T for v in loads.values()):
        raise ValueError("All zone loads must have the same length.")
    if any((v < 0).any() for v in loads.values()):
        raise ValueError("Load must be nonnegative.")
    if reserve_segments:
        top = max(s["value"] for s in reserve_segments)
        cheapest_release = shed_price - max(u["marginal_cost"] + carbon_price * u["emissions_rate"]
                                            for u in units)
        if top >= cheapest_release:
            # Shedding 1 MW of load frees 1 MW of capacity for reserve. If a reserve
            # block is worth more than shed price minus the fuel saved, the LP would
            # rather black out load than leave reserve short.
            raise ValueError("A reserve block is valued at or above the shed price minus the "
                             "highest offer; the clearing would shed load to hold reserve.")
    bid_zone = demand_bid_zone or zones[-1]
    sto_zone = (storage or {}).get("zone", zones[-1])

    V = _Vars()
    eff = [u["marginal_cost"] + carbon_price * u["emissions_rate"] for u in units]
    p = [[V.add(0.0, u["capacity"], eff[i]) for _ in range(T)] for i, u in enumerate(units)]
    shed = {z: [V.add(0.0, float(loads[z][t]), shed_price) for t in range(T)] for z in zones}
    bids = [[V.add(0.0, b["mw"], -b["value"]) for _ in range(T)] for b in (demand_bids or [])]
    res = segs = None
    if reserve_segments:
        res = [[V.add(0.0, u["capacity"], 0.0) for _ in range(T)] for u in units]
        segs = [[V.add(0.0, s["mw"], -s["value"]) for _ in range(T)] for s in reserve_segments]
    flow = [V.add(-line_limit_mw, line_limit_mw, 0.0) for _ in range(T)] if line_limit_mw is not None else None
    ch = dis = soc = None
    if storage:
        P, E = float(storage["power_mw"]), float(storage["energy_mwh"])
        ec, ed = float(storage["eta_charge"]), float(storage["eta_discharge"])
        if P < 0 or E < 0 or not (0 < ec <= 1 and 0 < ed <= 1):
            raise ValueError("Storage needs nonnegative ratings and efficiencies in (0, 1].")
        if fixed_storage is not None:
            fc, fd = (np.asarray(x, dtype=float) for x in fixed_storage)
            ch = [V.add(fc[t], fc[t], 0.0) for t in range(T)]
            dis = [V.add(fd[t], fd[t], 0.0) for t in range(T)]
        else:
            ch = [V.add(0.0, P, 0.0) for _ in range(T)]
            dis = [V.add(0.0, P, 0.0) for _ in range(T)]
        soc = [V.add(0.0, E, 0.0) for _ in range(T)]

    n = len(V.c)
    A_eq, b_eq, A_ub, b_ub = [], [], [], []
    bal_rows = {z: [] for z in zones}
    for z in zones:
        for t in range(T):
            row = np.zeros(n)
            for i in range(len(units)):
                if unit_zone[i] == z:
                    row[p[i][t]] = 1.0
            row[shed[z][t]] = 1.0
            if z == bid_zone:
                for blk in bids:
                    row[blk[t]] = -1.0
            if flow is not None:
                row[flow[t]] = -1.0 if z == zones[0] else 1.0
            if storage and z == sto_zone:
                row[dis[t]] = 1.0
                row[ch[t]] = -1.0
            bal_rows[z].append(len(A_eq))
            A_eq.append(row)
            b_eq.append(float(loads[z][t]))
    if storage:
        for t in range(T):
            row = np.zeros(n)
            row[soc[t]] = 1.0
            if t > 0:
                row[soc[t - 1]] = -1.0
            row[ch[t]] = -float(storage["eta_charge"])
            row[dis[t]] = 1.0 / float(storage["eta_discharge"])
            A_eq.append(row)
            b_eq.append(0.0)
        row = np.zeros(n)
        row[soc[T - 1]] = 1.0
        A_eq.append(row)
        b_eq.append(0.0)
    res_rows = []
    if reserve_segments:
        for i, u in enumerate(units):
            for t in range(T):
                row = np.zeros(n)
                row[p[i][t]] = 1.0
                row[res[i][t]] = 1.0
                A_ub.append(row)
                b_ub.append(u["capacity"])
        for t in range(T):
            row = np.zeros(n)
            for i in range(len(units)):
                row[res[i][t]] = -1.0
            for s in segs:
                row[s[t]] = 1.0
            res_rows.append(len(A_ub))
            A_ub.append(row)
            b_ub.append(0.0)

    out = linprog(
        c=np.array(V.c), A_eq=np.array(A_eq), b_eq=np.array(b_eq),
        A_ub=np.array(A_ub) if A_ub else None, b_ub=np.array(b_ub) if b_ub else None,
        bounds=list(zip(V.lb, V.ub)), method="highs",
    )
    if not out.success:
        raise RuntimeError(f"Clearing failed: {out.message}")
    x = out.x
    lmp = {z: np.array([out.eqlin.marginals[r] for r in bal_rows[z]]) for z in zones}
    gen = np.array([[x[p[i][t]] for t in range(T)] for i in range(len(units))])
    emis = np.array([u["emissions_rate"] for u in units]) @ gen
    fuel = np.array([u["marginal_cost"] for u in units]) @ gen
    result = {
        "zones": zones,
        "hours": T,
        "load_mw": {z: loads[z].copy() for z in zones},
        "lmp": lmp,
        "generation_mw": gen,
        "shed_mw": {z: np.array([x[v] for v in shed[z]]) for z in zones},
        "emissions_tco2": emis,
        "fuel_cost_usd": fuel,
        "carbon_payment_usd": carbon_price * emis,
        "objective_usd": float(out.fun),
        "unit_names": [u["name"] for u in units],
        "unit_zones": unit_zone,
    }
    if bids:
        result["bid_served_mw"] = np.array([[x[v] for v in blk] for blk in bids])
    if reserve_segments:
        result["reserve_mw"] = np.array([[x[res[i][t]] for t in range(T)] for i in range(len(units))])
        result["reserve_price"] = np.array([-out.ineqlin.marginals[r] for r in res_rows])
        result["reserve_held_mw"] = result["reserve_mw"].sum(axis=0)
    else:
        result["reserve_price"] = np.zeros(T)
    if flow is not None:
        result["flow_mw"] = np.array([x[v] for v in flow])
        # d(objective)/d(limit): the upper bound binds for West->East flow and the
        # lower bound (-limit) for East->West; both are reported as a nonnegative
        # USD/MWh value of one more MW of transfer capability.
        result["line_shadow_price"] = np.array(
            [-out.upper.marginals[v] + out.lower.marginals[v] for v in flow])
    if storage:
        result["charge_mw"] = np.array([x[v] for v in ch])
        result["discharge_mw"] = np.array([x[v] for v in dis])
        result["soc_mwh"] = np.array([x[v] for v in soc])
    return result


def finite_difference_price(units: Sequence[dict], load_mw, hour: int, zone: str = "system",
                            delta_mw: float = 0.01, **kwargs) -> float:
    """Central-difference d(objective)/d(load) in one hour and zone.

    Re-solves the whole clearing with load +/- delta in that hour and zone. Away
    from a kink (a unit or a reserve block exactly at a limit) this equals the
    reported LMP, which is how the dual-price sign convention is checked.
    """
    def shifted(sign: float):
        if isinstance(load_mw, dict):
            new = {z: np.array(v, dtype=float) for z, v in load_mw.items()}
        else:
            new = np.array(np.atleast_1d(load_mw), dtype=float)
        target = new[zone] if isinstance(new, dict) else new
        target[hour] += sign * delta_mw
        return new
    up = clear_market(units, shifted(+1.0), **kwargs)["objective_usd"]
    down = clear_market(units, shifted(-1.0), **kwargs)["objective_usd"]
    return (up - down) / (2.0 * delta_mw)


def unit_net_revenue(result: dict, units: Sequence[dict], carbon_price: float = 0.0) -> np.ndarray:
    """Per-unit operating profit over the cleared hours (USD), before fixed cost.

    Energy: (zonal price - marginal cost - carbon price * emissions rate) * p.
    Reserve: reserve price * reserve held (reserve has no offer cost here).
    """
    out = np.zeros(len(units))
    for i, u in enumerate(units):
        price = result["lmp"][result["unit_zones"][i]]
        eff = u["marginal_cost"] + carbon_price * u["emissions_rate"]
        out[i] = float(np.sum((price - eff) * result["generation_mw"][i]))
        if "reserve_mw" in result:
            out[i] += float(np.sum(result["reserve_price"] * result["reserve_mw"][i]))
    return out


def unit_reserve_revenue(result: dict) -> np.ndarray:
    if "reserve_mw" not in result:
        return np.zeros(result["generation_mw"].shape[0])
    return result["reserve_mw"] @ result["reserve_price"]


# --------------------------------------------------------------------------
# Step 0: benchmark
# --------------------------------------------------------------------------
def baseline_single_hour(units: Sequence[dict], demand_mw: float, carbon_price: float = 0.0,
                         dr_max_mw: float = 0.0, dr_cost: float = 1000.0) -> dict:
    """The merit-order-dispatch formulation expressed in the general clearing.

    The baseline's demand-response reduction d (cost k, 0 <= d <= d_max) is a
    demand bid of d_max MW at value k on top of D - d_max MW of fixed load:
    serving the block is the same as not reducing. The objectives differ by
    the constant k * d_max; primal dispatch and the price are identical.
    """
    if dr_max_mw > demand_mw:
        raise ValueError("Demand-response capability cannot exceed demand.")
    bids = [{"name": "dr", "mw": dr_max_mw, "value": dr_cost}] if dr_max_mw > 0 else None
    r = clear_market(units, [demand_mw - dr_max_mw], carbon_price=carbon_price,
                     shed_price=1e6, demand_bids=bids)
    served_bid = float(r["bid_served_mw"][0, 0]) if bids else 0.0
    if r["shed_mw"]["system"][0] > TOL:
        raise ValueError("Infeasible demand for the available generation and demand response.")
    return {
        "price": float(r["lmp"]["system"][0]),
        "generation_mw": r["generation_mw"][:, 0],
        "demand_response_mw": dr_max_mw - served_bid,
        "emissions_tco2": float(r["emissions_tco2"][0]),
        "fuel_cost_usd": float(r["fuel_cost_usd"][0]),
        "objective_usd": r["objective_usd"] + dr_cost * dr_max_mw,
    }


# --------------------------------------------------------------------------
# Step 1: carbon
# --------------------------------------------------------------------------
def switching_prices(units: Sequence[dict]) -> list[dict]:
    """Carbon prices at which two units swap places in the merit order.

    Unit i (cheaper fuel, dirtier) and j swap where c_i + tau e_i = c_j + tau e_j,
    i.e. tau* = (c_j - c_i) / (e_i - e_j), when that is positive.
    """
    out = []
    for a in range(len(units)):
        for b in range(a + 1, len(units)):
            ui, uj = units[a], units[b]
            de = ui["emissions_rate"] - uj["emissions_rate"]
            dc = uj["marginal_cost"] - ui["marginal_cost"]
            if abs(de) < 1e-12:
                continue
            tau = dc / de
            if tau > 0:
                dirty, clean = (ui, uj) if de > 0 else (uj, ui)
                out.append({"dirtier": dirty["name"], "cleaner": clean["name"],
                            "tau_usd_per_tco2": tau})
    return sorted(out, key=lambda d: d["tau_usd_per_tco2"])


def marginal_unit(units: Sequence[dict], generation: Sequence[float]) -> str | None:
    for u, g in zip(units, generation):
        if TOL < g < u["capacity"] - TOL:
            return u["name"]
    return None


def carbon_sweep(units: Sequence[dict], demand_mw: float, taus: Iterable[float]) -> list[dict]:
    """Price, emissions, pass-through and rents across carbon prices at one load."""
    rows = []
    switch = [s["tau_usd_per_tco2"] for s in switching_prices(units)]
    for tau in taus:
        r = baseline_single_hour(units, demand_mw, carbon_price=tau)
        h = 0.5
        lo = baseline_single_hour(units, demand_mw, carbon_price=max(tau - h, 0.0))["price"]
        hi = baseline_single_hour(units, demand_mw, carbon_price=tau + h)["price"]
        rents = [(r["price"] - u["marginal_cost"] - tau * u["emissions_rate"]) * g
                 for u, g in zip(units, r["generation_mw"])]
        rows.append({
            "carbon_price": float(tau),
            "price": r["price"],
            "marginal_unit": marginal_unit(units, r["generation_mw"]),
            "pass_through": (hi - lo) / (tau + h - max(tau - h, 0.0)),
            "emissions_tco2": r["emissions_tco2"],
            "carbon_payment_usd": tau * r["emissions_tco2"],
            "consumer_energy_payment_usd": r["price"] * demand_mw,
            "generation_mw": list(r["generation_mw"]),
            "inframarginal_rent_usd": rents,
            "at_switching_price": any(abs(tau - s) < 1e-9 for s in switch),
        })
    return rows


# --------------------------------------------------------------------------
# Step 2: demand response in the clearing
# --------------------------------------------------------------------------
def _effective_bid(case: str, value: float, retail_rate: float) -> float:
    """Willingness to consume a flexible block, net of what reducing would earn."""
    if case == "efficient":
        return value
    if case == "full_lmp":
        return value - retail_rate
    if case == "net_lmp":
        return value if value >= retail_rate else value - retail_rate
    raise ValueError(f"Unknown demand-response case {case!r}")


def dr_compensation_cases(units: Sequence[dict], fixed_load_mw: float, bids: Sequence[dict],
                          retail_rate: float, voll: float, carbon_price: float = 0.0) -> dict:
    """Clear the same hour under four treatments of flexible load.

    no_response:   flexible blocks are fixed load (no price signal reaches them).
    efficient:     blocks bid their true value v: welfare-maximizing benchmark.
    full_lmp:      a customer on a flat retail rate r is paid the full energy
                   price for each MWh it reduces below its baseline. Reducing
                   saves r on the bill and earns the price, so it reduces when
                   price > v - r; it acts as a bid at v - r.
    net_lmp:       the payment is max(price - r, 0). Where price >= r reducing
                   pays price in total, so a block with v >= r bids v again
                   (the efficient bid). A block with v < r would not consume
                   at the flat rate anyway; it is given a bid of v - r < 0, so
                   it is never served at a nonnegative price, exactly as under
                   full_lmp. With price >= every such r the result equals
                   efficient; below that the flat retail rate itself, not the
                   DR payment, is what distorts consumption.
    Welfare is always scored with the true values v. A case is flagged as
    degenerate when an effective bid ties the cleared price, because the
    cleared quantity of that block is then not unique.
    """
    total_flex = sum(b["mw"] for b in bids)
    cases = {}
    for case in ("no_response", "efficient", "full_lmp", "net_lmp"):
        if case == "no_response":
            r = clear_market(units, [fixed_load_mw + total_flex], carbon_price=carbon_price, shed_price=voll)
            served = np.array([b["mw"] for b in bids], dtype=float)
            shed = float(r["shed_mw"]["system"][0])
            # Shedding is pro rata across all load in this case; for welfare the
            # shed MW are charged at VOLL, which is how the clearing priced them.
        else:
            eff_bids = [{"name": b["name"], "mw": b["mw"],
                         "value": _effective_bid(case, b["value"], retail_rate)} for b in bids]
            r = clear_market(units, [fixed_load_mw], carbon_price=carbon_price,
                             shed_price=voll, demand_bids=eff_bids)
            served = r["bid_served_mw"][:, 0]
            shed = float(r["shed_mw"]["system"][0])
        price = float(r["lmp"]["system"][0])
        gen_cost = float(r["fuel_cost_usd"][0] + r["carbon_payment_usd"][0])
        flex_value = float(sum(b["value"] * s for b, s in zip(bids, served)))
        reduced = total_flex - float(served.sum())
        # The fixed load's own value is the same constant in every case and is omitted.
        welfare = flex_value - gen_cost - voll * shed
        dr_payment = {"full_lmp": price, "net_lmp": max(price - retail_rate, 0.0)}.get(case, 0.0) * reduced
        degenerate = case != "no_response" and any(
            abs(_effective_bid(case, b["value"], retail_rate) - price) < 1e-9 for b in bids)
        cases[case] = {
            "price": price,
            "flex_served_mw": served.tolist(),
            "reduction_mw": reduced,
            "shed_mw": shed,
            "generation_mw": r["generation_mw"][:, 0].tolist(),
            "welfare_usd": welfare,
            "dr_payment_usd": dr_payment,
            "degenerate": degenerate,
        }
    best = cases["efficient"]["welfare_usd"]
    for c in cases.values():
        c["welfare_loss_vs_efficient_usd"] = best - c["welfare_usd"]
    return cases


# --------------------------------------------------------------------------
# Step 3: scarcity pricing and revenue adequacy
# --------------------------------------------------------------------------
def design_reserve_curve(design: str, params: dict) -> tuple[list[dict] | None, float]:
    """Return (reserve segments, shed price) for a named design."""
    voll = float(params["voll_usd_per_mwh"])
    if design == "energy_only_capped":
        return None, float(params["energy_only_offer_cap_usd_per_mwh"])
    if design == "energy_only_voll":
        return None, voll
    if design == "fixed_reserve_penalty":
        return fixed_requirement_segments(float(params["fixed_reserve_requirement_mw"]),
                                          float(params["fixed_reserve_shortage_penalty_usd_per_mwh"])), voll
    if design == "ordc":
        return ordc_segments(voll, float(params["ordc_mean_loss_mw"]), float(params["ordc_std_loss_mw"]),
                             float(params["ordc_segment_mw"]), float(params["ordc_max_reserve_mw"]),
                             float(params.get("ordc_reference_energy_price_usd_per_mwh", 0.0))), voll
    raise ValueError(f"Unknown design {design!r}")


DESIGNS = ("energy_only_capped", "energy_only_voll", "fixed_reserve_penalty", "ordc")


def annual_revenue(units: Sequence[dict], days: dict, design: str, params: dict,
                   load_scale: dict | None = None, storage: dict | None = None,
                   carbon_price: float = 0.0) -> dict:
    """Weighted annual operating revenue per unit under one market design.

    Each representative day is cleared on its own (24 chronological hours) and
    weighted by its days per year. Returns USD/MW-year by unit for energy
    margin, reserve revenue, their sum, fixed cost and missing money, plus
    system totals.
    """
    segs, shed_price = design_reserve_curve(design, params)
    cap = np.array([u["capacity"] for u in units])
    energy = np.zeros(len(units))
    reserve = np.zeros(len(units))
    totals = {"consumer_energy_usd": 0.0, "consumer_reserve_usd": 0.0, "shed_mwh": 0.0,
              "scarcity_hours": 0.0, "max_price": 0.0, "production_cost_usd": 0.0,
              "storage_net_revenue_usd": 0.0}
    per_day = {}
    for name, d in days.items():
        load = d["load_mw"] * (load_scale or {}).get(name, 1.0)
        r = clear_market(units, load, carbon_price=carbon_price, shed_price=shed_price,
                         reserve_segments=segs, storage=storage)
        w = d["weight_days"]
        rr = unit_reserve_revenue(r)
        energy += w * (unit_net_revenue(r, units, carbon_price) - rr)
        reserve += w * rr
        price = r["lmp"]["system"]
        served = load - r["shed_mw"]["system"]
        totals["consumer_energy_usd"] += w * float(price @ served)
        if storage:
            # Consumers pay for served load only; the store buys and sells at the same prices.
            totals["storage_net_revenue_usd"] += w * float(price @ (r["discharge_mw"] - r["charge_mw"]))
        totals["consumer_reserve_usd"] += w * float(r["reserve_price"] @ r.get("reserve_held_mw", np.zeros(len(load))))
        totals["shed_mwh"] += w * float(r["shed_mw"]["system"].sum())
        top_cost = max(u["marginal_cost"] + carbon_price * u["emissions_rate"] for u in units)
        # A scarcity hour is priced at least 1 USD/MWh above the highest offer.
        totals["scarcity_hours"] += w * float(np.sum(price > top_cost + 1.0))
        totals["max_price"] = max(totals["max_price"], float(price.max()))
        totals["production_cost_usd"] += w * float(r["fuel_cost_usd"].sum())
        per_day[name] = r
    fixed = np.array([u["fixed_cost"] for u in units])
    net = (energy + reserve) / np.where(cap > 0, cap, 1.0)
    return {
        "design": design,
        "units": [u["name"] for u in units],
        "energy_margin_per_mw_yr": energy / np.where(cap > 0, cap, 1.0),
        "reserve_revenue_per_mw_yr": reserve / np.where(cap > 0, cap, 1.0),
        "net_revenue_per_mw_yr": net,
        "fixed_cost_per_mw_yr": fixed,
        "missing_money_per_mw_yr": np.maximum(fixed - net, 0.0),
        "totals": totals,
        "per_day": per_day,
    }


def capacity_price_to_retain(rev: dict, unit_name: str) -> float:
    """Uniform capacity price (USD/MW-yr) that closes one unit's missing money."""
    i = rev["units"].index(unit_name)
    return float(rev["missing_money_per_mw_yr"][i])


# --------------------------------------------------------------------------
# Step 4: storage in the clearing
# --------------------------------------------------------------------------
def storage_price_effect(units: Sequence[dict], load: Sequence[float], params: dict,
                         design: str = "ordc", price_taker_solver=None) -> dict:
    """Compare a price-taker revenue estimate with storage cleared in the market.

    price_taker_solver(prices, energy, power, eta_c, eta_d) -> (charge, discharge)
    is supplied by run.py from the storage-arbitrage lab, so the price-taker
    schedule is that lab's own LP. Three numbers come out:
      estimate:   price-taker schedule valued at the no-storage prices;
      executed:   the same schedule forced into the clearing, valued at the
                  prices it actually produces;
      cleared:    storage co-optimized in the clearing (competitive operation).
    The system saving is the drop in the clearing objective when the battery is
    cleared, which is the welfare the battery adds in this model.
    """
    segs, shed_price = design_reserve_curve(design, params)
    sto = {"power_mw": params["battery_power_mw"], "energy_mwh": params["battery_energy_mwh"],
           "eta_charge": params["battery_charge_efficiency"],
           "eta_discharge": params["battery_discharge_efficiency"]}
    base = clear_market(units, load, shed_price=shed_price, reserve_segments=segs)
    pi0 = base["lmp"]["system"]
    if price_taker_solver is None:
        price_taker_solver = _price_taker_schedule
    c0, d0 = price_taker_solver(list(pi0), sto["energy_mwh"], sto["power_mw"],
                                sto["eta_charge"], sto["eta_discharge"])
    c0, d0 = np.asarray(c0), np.asarray(d0)
    estimate = float(pi0 @ (d0 - c0))
    executed = clear_market(units, load, shed_price=shed_price, reserve_segments=segs,
                            storage=sto, fixed_storage=(c0, d0))
    cleared = clear_market(units, load, shed_price=shed_price, reserve_segments=segs, storage=sto)
    rev = lambda r: float(r["lmp"]["system"] @ (r["discharge_mw"] - r["charge_mw"]))
    return {
        "prices_without_storage": pi0,
        "prices_executed": executed["lmp"]["system"],
        "prices_cleared": cleared["lmp"]["system"],
        "reserve_price_without_storage": base["reserve_price"],
        "reserve_price_cleared": cleared["reserve_price"],
        "price_taker_charge": c0,
        "price_taker_discharge": d0,
        "cleared_charge": cleared["charge_mw"],
        "cleared_discharge": cleared["discharge_mw"],
        "estimate_usd": estimate,
        "executed_usd": rev(executed),
        "cleared_usd": rev(cleared),
        "system_saving_usd": base["objective_usd"] - cleared["objective_usd"],
        "consumer_saving_usd": float(pi0 @ load + base["reserve_price"] @ base["reserve_held_mw"]
                                     - cleared["lmp"]["system"] @ load
                                     - cleared["reserve_price"] @ cleared["reserve_held_mw"]),
    }


def _price_taker_schedule(prices, energy, power, eta_c, eta_d):
    """Fallback price-taker LP (same formulation as storage-arbitrage)."""
    T = len(prices)
    c = np.concatenate([np.asarray(prices), -np.asarray(prices), np.zeros(T)])
    A = np.zeros((T + 1, 3 * T))
    for t in range(T):
        A[t, t] = eta_c
        A[t, T + t] = -1.0 / eta_d
        A[t, 2 * T + t] = -1.0
        if t > 0:
            A[t, 2 * T + t - 1] = 1.0
    A[T, 3 * T - 1] = 1.0
    out = linprog(c, A_eq=A, b_eq=np.zeros(T + 1),
                  bounds=[(0, power)] * (2 * T) + [(0, energy)] * T, method="highs")
    return out.x[:T], out.x[T:2 * T]


# --------------------------------------------------------------------------
# Step 5: two zones
# --------------------------------------------------------------------------
def two_zone_carbon_sweep(units: Sequence[dict], west_load: float, east_load: float,
                          line_limit: float, taus: Iterable[float]) -> list[dict]:
    zones = list(dict.fromkeys(u["zone"] for u in units))
    rows = []
    for tau in taus:
        r = clear_market(units, {zones[0]: [west_load], zones[1]: [east_load]},
                         carbon_price=tau, shed_price=1e5, line_limit_mw=line_limit)
        p0, p1 = float(r["lmp"][zones[0]][0]), float(r["lmp"][zones[1]][0])
        f = float(r["flow_mw"][0])
        rows.append({
            "carbon_price": float(tau),
            f"price_{zones[0]}": p0,
            f"price_{zones[1]}": p1,
            "flow_mw": f,
            "line_binding": abs(abs(f) - line_limit) < TOL,
            "line_shadow_price": float(r["line_shadow_price"][0]),
            "congestion_rent_usd": (p1 - p0) * f,
            "emissions_tco2": float(r["emissions_tco2"][0]),
            "generation_mw": r["generation_mw"][:, 0].tolist(),
        })
    return rows
