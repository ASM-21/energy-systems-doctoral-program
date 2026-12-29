"""Externalities, damages and discounting for Y3-01 Problem Set 1.

Standard library only. All inputs in the default case are synthetic and are
not calibrated to any published estimate of the social cost of carbon.

Conventions (annual, discrete time):

* A ton emitted in year 0 is in the atmosphere from year 1 on. The share
  still airborne in year t is f(t) = sum_i a_i * q_i**t with q_i = exp(-1/tau_i)
  (q = 1 for a permanent box, tau = None).
* Marginal damage in year t per ton still airborne is m0 * (1 + g)**t.
* Damages in year t are discounted by (1 + r)**-t.
"""
from __future__ import annotations

import argparse
import json
import math
from typing import Iterable, Sequence

Box = tuple[float, float | None]  # (share a_i, e-folding time tau_i in years or None)


# ---------------------------------------------------------------- flow pollutant
def flow_welfare(e: float, a: float, b: float, d: float) -> float:
    """Net benefit of emissions e with MB(e) = a - b e and MD(e) = d e."""
    return a * e - 0.5 * b * e * e - 0.5 * d * e * e


def pigouvian_flow(a: float, b: float, d: float) -> dict:
    """First best for a flow pollutant with linear marginal benefit and damage.

    Returns emissions without policy, at the optimum, the Pigouvian tax and the
    deadweight loss of doing nothing (all in the units of a, b and d).
    """
    if a <= 0 or b <= 0 or d < 0:
        raise ValueError("need a > 0, b > 0, d >= 0")
    e_free = a / b
    e_opt = a / (b + d)
    tax = d * e_opt
    dwl = flow_welfare(e_opt, a, b, d) - flow_welfare(e_free, a, b, d)
    return {"e_free": e_free, "e_opt": e_opt, "tax": tax, "dwl_no_policy": dwl}


def flow_outcome_at_tax(tax: float, a: float, b: float, d: float) -> dict:
    """Emissions and welfare loss against the optimum when firms face a tax."""
    e = max(0.0, (a - tax) / b)
    opt = pigouvian_flow(a, b, d)
    loss = flow_welfare(opt["e_opt"], a, b, d) - flow_welfare(e, a, b, d)
    return {"emissions": e, "loss_vs_optimum": loss}


# --------------------------------------------------------------- stock pollutant
def stock_scc(m: float, r: float, delta: float, g: float = 0.0) -> float:
    """Exact PV of one ton added to a stock that decays at rate delta per year.

    Damage per ton of stock is m * (1 + g)**t in year t >= 1; the ton's
    remaining stock in year t is (1 - delta)**(t - 1). The sum
    sum_{t>=1} m (1+g)^t (1-delta)^(t-1) / (1+r)^t equals
    m (1+g) / (r - g + delta (1+g)), finite when (1+g)(1-delta) < 1+r.
    """
    denom = r - g + delta * (1.0 + g)
    if denom <= 0:
        raise ValueError("damages grow at least as fast as they are discounted and decay; PV is infinite")
    return m * (1.0 + g) / denom


def stock_scc_continuous(m: float, r: float, delta: float, g: float = 0.0) -> float:
    """Continuous-time counterpart m / (r + delta - g)."""
    denom = r + delta - g
    if denom <= 0:
        raise ValueError("r + delta - g must be positive")
    return m / denom


# ------------------------------------------------------------- impulse response
def airborne_fraction(t: int, boxes: Sequence[Box]) -> float:
    return sum(a * (1.0 if tau is None else math.exp(-t / tau)) for a, tau in boxes)


def _ratios(g: float, r: float, boxes: Sequence[Box]) -> list[tuple[float, float]]:
    out = []
    for a, tau in boxes:
        q = 1.0 if tau is None else math.exp(-1.0 / tau)
        out.append((a, q * (1.0 + g) / (1.0 + r)))
    return out


def pv_damages(m0: float, g: float, r: float, boxes: Sequence[Box], horizon: int | None) -> float:
    """Closed-form PV of one ton's damages over years 1..horizon (None = infinite)."""
    if r <= -1:
        raise ValueError("r must exceed -100%")
    total = 0.0
    for a, x in _ratios(g, r, boxes):
        if horizon is None:
            if x >= 1:
                raise ValueError("infinite horizon PV diverges: (1+g) q >= 1+r for a box")
            total += a * x / (1.0 - x)
        elif abs(x - 1.0) < 1e-15:
            total += a * horizon
        else:
            total += a * x * (1.0 - x ** horizon) / (1.0 - x)
    return m0 * total


def pv_damages_sum(m0: float, g: float, r: float, boxes: Sequence[Box], horizon: int) -> float:
    """Brute-force year-by-year sum, used to check pv_damages."""
    return sum(m0 * (1.0 + g) ** t * airborne_fraction(t, boxes) / (1.0 + r) ** t
               for t in range(1, horizon + 1))


def share_beyond(m0: float, g: float, r: float, boxes: Sequence[Box], cut: int, horizon: int) -> float:
    """Share of the horizon PV that comes from years after `cut`."""
    full = pv_damages(m0, g, r, boxes, horizon)
    return 1.0 - pv_damages(m0, g, r, boxes, cut) / full


def ramsey_rate(rho: float, eta: float, g: float) -> float:
    """Ramsey consumption discount rate r = rho + eta * g (the approximation used here)."""
    return rho + eta * g


def certainty_equivalent_rate(rates: Sequence[float], probs: Sequence[float], t: int) -> float:
    """Annual rate R(t) with (1+R)^-t equal to the expected discount factor at year t."""
    if abs(sum(probs) - 1.0) > 1e-12 or len(rates) != len(probs):
        raise ValueError("probabilities must match rates and sum to 1")
    factor = sum(p * (1.0 + r) ** -t for r, p in zip(rates, probs))
    return factor ** (-1.0 / t) - 1.0


def pv_damages_uncertain_rate(m0: float, g: float, rates: Sequence[float], probs: Sequence[float],
                              boxes: Sequence[Box], horizon: int) -> float:
    """PV when the constant rate is unknown: the expectation of the discount factor."""
    return sum(p * pv_damages(m0, g, r, boxes, horizon) for r, p in zip(rates, probs))


# ------------------------------------------------------------------ default case
CASE = {
    "flow": {"a": 120.0, "b": 0.4, "d": 0.2},          # $/t and $/t per Mt
    "stock": {"m": 2.0, "delta": 0.01, "r": 0.03, "g_values": [0.0, 0.01]},
    "boxes": [(0.2, None), (0.3, 300.0), (0.3, 40.0), (0.2, 5.0)],
    "m0": 1.50,                                          # $ per airborne ton per year
    "g": 0.015,
    "horizon": 300,
    "constant_rates": [0.015, 0.02, 0.025, 0.03, 0.05],
    "ramsey": [(0.005, 1.0), (0.001, 1.5), (0.005, 2.0)],
    "uncertain_rates": {"rates": [0.01, 0.05], "probs": [0.5, 0.5],
                        "years": [1, 10, 50, 100, 200, 300]},
    "growth_values": [0.01, 0.015, 0.02],
}


def run_case(case: dict = CASE) -> dict:
    f = case["flow"]
    flow = pigouvian_flow(f["a"], f["b"], f["d"])
    avg_tax = 0.5 * f["d"] * flow["e_opt"]
    flow["average_damage_tax"] = avg_tax
    flow["at_average_damage_tax"] = flow_outcome_at_tax(avg_tax, f["a"], f["b"], f["d"])

    s = case["stock"]
    stock = {f"g_{g:.3f}": {"discrete": stock_scc(s["m"], s["r"], s["delta"], g),
                            "continuous": stock_scc_continuous(s["m"], s["r"], s["delta"], g)}
             for g in s["g_values"]}

    boxes, m0, g, H = case["boxes"], case["m0"], case["g"], case["horizon"]
    constant = {}
    for r in case["constant_rates"]:
        constant[f"{r:.3f}"] = {
            "pv_horizon": pv_damages(m0, g, r, boxes, H),
            "pv_first_100": pv_damages(m0, g, r, boxes, 100),
            "share_after_100": share_beyond(m0, g, r, boxes, 100, H),
        }
    ramsey = {}
    for rho, eta in case["ramsey"]:
        rows = {}
        for gg in case["growth_values"]:
            r = ramsey_rate(rho, eta, gg)
            rows[f"g_{gg:.3f}"] = {"r": r, "pv_horizon": pv_damages(m0, gg, r, boxes, H),
                                   "share_after_100": share_beyond(m0, gg, r, boxes, 100, H)}
        ramsey[f"rho_{rho:.3f}_eta_{eta:.1f}"] = rows
    u = case["uncertain_rates"]
    uncertain = {
        "ce_rate_by_year": {str(t): certainty_equivalent_rate(u["rates"], u["probs"], t) for t in u["years"]},
        "pv_expected_factor": pv_damages_uncertain_rate(m0, g, u["rates"], u["probs"], boxes, H),
        "pv_at_mean_rate": pv_damages(m0, g, sum(r * p for r, p in zip(u["rates"], u["probs"])), boxes, H),
    }
    airborne = {str(t): airborne_fraction(t, boxes) for t in (1, 10, 50, 100, 300)}
    return {"synthetic_data": True, "flow": flow, "stock": stock, "airborne_fraction": airborne,
            "constant_rates": constant, "ramsey": ramsey, "uncertain_rate": uncertain}


def _round(obj, nd=6):
    if isinstance(obj, float):
        return round(obj, nd)
    if isinstance(obj, dict):
        return {k: _round(v, nd) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_round(v, nd) for v in obj]
    return obj


def main(argv: Iterable[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--output-json", help="write results to this file as well as printing them")
    args = p.parse_args(argv)
    out = _round(run_case())
    text = json.dumps(out, indent=2, sort_keys=True)
    print(text)
    if args.output_json:
        with open(args.output_json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")


if __name__ == "__main__":
    main()
