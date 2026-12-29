"""Synthetic three-class case for Y2-03 Problem Set 6.

Every input in this file is synthetic and chosen for teaching. The hourly
class loads come from smooth seasonal and daily shape formulas, not from any
utility's data. Run ``python ps6_case.py`` to print every number used in the
Problem Set 6 solutions as JSON.
"""
from __future__ import annotations

import argparse
import json
import math

from bill_distributions import (bill_change_distribution, breakeven_kwh, calibrate_energy_rate,
                                sample_customers)
from cost_allocators import (DAYS_PER_MONTH, DEMAND_METHODS, allocate_with_factors, class_load_determinants,
                             demand_allocator, energy_allocator, minimum_system_split,
                             weighted_customer_allocator, zero_intercept_split)
from investment_deferral import (DeferralCase, best_threshold, deterministic_plan, lattice_policy,
                                 optimal_deferral, policy_cost, simulate_policy, symmetric_case,
                                 threshold_policy)
from utility_regulation import class_totals

CLASSES = ("residential", "small_commercial", "large_power")
SECONDARY_CLASSES = ("residential", "small_commercial")  # large power takes primary service

CUSTOMERS = {"residential": 400_000, "small_commercial": 50_000, "large_power": 500}
CUSTOMER_WEIGHTS = {"residential": 1.0, "small_commercial": 2.0, "large_power": 20.0}
ANNUAL_ENERGY_MWH = {"residential": 4_000_000, "small_commercial": 2_500_000, "large_power": 3_500_000}

# Annual distribution revenue requirement by functional pool, $ (synthetic).
POOLS = {
    "customer_services": 48_000_000,      # meters, services, billing: weighted customers
    "secondary_plant": 108_000_000,       # line transformers and secondary: classified
    "primary_substation": 114_000_000,    # primary lines and substations: demand allocator
    "energy_related": 30_000_000,         # energy-varying O&M: annual energy
}

# Synthetic line-transformer inventory used to classify the secondary pool.
TRANSFORMER_KVA = (10, 25, 50, 75, 100, 167)
TRANSFORMER_UNIT_COST = (1_180, 1_700, 2_380, 3_120, 3_950, 5_880)
TRANSFORMER_COUNT = (9_000, 22_000, 18_000, 6_000, 3_000, 2_000)

BASE_DEMAND_METHOD = "12CP"
BASE_CLASSIFICATION = "zero_intercept"
CLASSIFICATIONS = ("all_demand", "zero_intercept", "minimum_system")


def _bump(x: float, center: float, width: float) -> float:
    return math.exp(-((x - center) / width) ** 2)


def _shape(cls: str, day: int, hour: int) -> float:
    weekend = day % 7 in (5, 6)  # day 0 is a Monday
    season = math.cos(2 * math.pi * (day - 200) / 365)  # +1 near 19 July, -1 near 17 January
    if cls == "residential":
        seasonal = 1 + 0.22 * season + 0.10 * season * season
        daily = 0.70 + 0.45 * _bump(hour, 18, 3) + 0.12 * _bump(hour, 8, 2)
        return seasonal * daily * (1.04 if weekend else 1.0)
    if cls == "small_commercial":
        seasonal = 1 + 0.14 * season
        daily = 0.55 + (0.25 if weekend else 0.60) * _bump(hour, 14, 4)
        return seasonal * daily
    if cls == "large_power":
        seasonal = 1 + 0.03 * season
        daily = 0.90 + 0.10 * _bump(hour, 12, 6)
        return seasonal * daily * (0.88 if weekend else 1.0)
    raise ValueError(f"unknown class {cls}")


def synthetic_class_loads() -> dict[str, list[float]]:
    """Hourly MW for each class, scaled so each class's energy matches ANNUAL_ENERGY_MWH."""
    days = sum(DAYS_PER_MONTH)
    loads = {}
    for cls in CLASSES:
        raw = [_shape(cls, d, h) for d in range(days) for h in range(24)]
        scale = ANNUAL_ENERGY_MWH[cls] / sum(raw)
        loads[cls] = [scale * v for v in raw]
    return loads


def classification_fraction(method: str) -> float:
    if method == "all_demand":
        return 0.0
    if method == "zero_intercept":
        return zero_intercept_split(TRANSFORMER_KVA, TRANSFORMER_UNIT_COST, TRANSFORMER_COUNT)["customer_fraction"]
    if method == "minimum_system":
        return minimum_system_split(TRANSFORMER_KVA, TRANSFORMER_UNIT_COST, TRANSFORMER_COUNT)["customer_fraction"]
    raise ValueError(f"classification must be one of {CLASSIFICATIONS}")


def class_revenue_responsibility(determinants: dict, demand_method: str, classification: str) -> dict:
    """Allocate the synthetic revenue requirement for one allocator/classification pair."""
    f = classification_fraction(classification)
    pools = {
        "customer_services": POOLS["customer_services"],
        "secondary_customer": POOLS["secondary_plant"] * f,
        "secondary_demand": POOLS["secondary_plant"] * (1 - f),
        "primary_substation": POOLS["primary_substation"],
        "energy_related": POOLS["energy_related"],
    }
    secondary_customers = {c: CUSTOMERS[c] for c in SECONDARY_CLASSES}
    factors = {
        "customer_services": weighted_customer_allocator(CUSTOMERS, CUSTOMER_WEIGHTS),
        "secondary_customer": weighted_customer_allocator(secondary_customers),
        "secondary_demand": demand_allocator(determinants, "NCP", SECONDARY_CLASSES),
        "primary_substation": demand_allocator(determinants, demand_method),
        "energy_related": energy_allocator(determinants),
    }
    allocations = allocate_with_factors(pools, factors)
    totals = {c: class_totals(allocations).get(c, 0.0) for c in CLASSES}
    return {"pools": pools, "allocations": allocations, "class_totals": totals,
            "class_shares": {c: totals[c] / sum(totals.values()) for c in CLASSES}}


def allocation_results() -> dict:
    loads = synthetic_class_loads()
    det = class_load_determinants(loads)
    factors = {m: demand_allocator(det, m) for m in DEMAND_METHODS}
    factors["energy"] = energy_allocator(det)
    grid = {}
    for cls_method in CLASSIFICATIONS:
        for m in DEMAND_METHODS:
            grid[f"{m}|{cls_method}"] = class_revenue_responsibility(det, m, cls_method)["class_totals"]
    base = grid[f"{BASE_DEMAND_METHOD}|{BASE_CLASSIFICATION}"]
    ranges = {c: {"min": min(v[c] for v in grid.values()), "max": max(v[c] for v in grid.values())}
              for c in CLASSES}
    return {
        "determinants": det,
        "class_load_factors": {c: det["classes"][c]["average_mw"] / det["classes"][c]["ncp_mw"] for c in CLASSES},
        "primary_demand_factors": factors,
        "transformer_classification": {
            "zero_intercept": zero_intercept_split(TRANSFORMER_KVA, TRANSFORMER_UNIT_COST, TRANSFORMER_COUNT),
            "minimum_system": minimum_system_split(TRANSFORMER_KVA, TRANSFORMER_UNIT_COST, TRANSFORMER_COUNT),
        },
        "base_case": class_revenue_responsibility(det, BASE_DEMAND_METHOD, BASE_CLASSIFICATION),
        "class_totals_grid": grid,
        "class_total_range": ranges,
        "base_key": f"{BASE_DEMAND_METHOD}|{BASE_CLASSIFICATION}",
        "base_class_totals": base,
    }


# Residential bill sample (synthetic).
BILL_SAMPLE = {"n": 5_000, "seed": 2603, "median_kwh": 8_600.0, "sigma": 0.55,
               "load_factor_low": 0.25, "load_factor_high": 0.55}
CURRENT_FIXED = 12.0
REDESIGN_FIXED = 25.0
RESIDENTIAL_DEMAND_CHARGE = 4.0


def bill_results(alloc: dict) -> dict:
    customers = sample_customers(**BILL_SAMPLE)
    n_class = CUSTOMERS["residential"]
    base_rev = alloc["base_class_totals"]["residential"] / n_class * BILL_SAMPLE["n"]
    grid = alloc["class_totals_grid"]
    alt_key = "1CP|minimum_system"
    alt_rev = grid[alt_key]["residential"] / n_class * BILL_SAMPLE["n"]
    current = calibrate_energy_rate(customers, base_rev, CURRENT_FIXED)
    scenarios = {
        "A_allocator_change_same_structure": calibrate_energy_rate(customers, alt_rev, CURRENT_FIXED),
        "B_higher_fixed_charge_revenue_neutral": calibrate_energy_rate(customers, base_rev, REDESIGN_FIXED),
        "C_allocator_change_and_higher_fixed": calibrate_energy_rate(customers, alt_rev, REDESIGN_FIXED),
        "D_residential_demand_charge_revenue_neutral": calibrate_energy_rate(
            customers, base_rev, CURRENT_FIXED, RESIDENTIAL_DEMAND_CHARGE),
    }
    kwh = sorted(c["annual_kwh"] for c in customers)
    out = {
        "sample": dict(BILL_SAMPLE),
        "sample_mean_kwh": sum(kwh) / len(kwh),
        "sample_median_kwh": (kwh[len(kwh) // 2 - 1] + kwh[len(kwh) // 2]) / 2,
        "class_revenue_per_customer_base": alloc["base_class_totals"]["residential"] / n_class,
        "class_revenue_per_customer_alt": grid[alt_key]["residential"] / n_class,
        "alt_key": alt_key,
        "current_tariff": current,
        "scenarios": {},
    }
    for name, tariff in scenarios.items():
        dist = bill_change_distribution(customers, current, tariff)
        dist["tariff"] = tariff
        dist["breakeven_kwh"] = breakeven_kwh(current, tariff)
        dist["fixed_revenue_share_new"] = tariff["fixed_per_month"] * 12 / dist["mean_new_bill"]
        out["scenarios"][name] = dist
    out["fixed_revenue_share_current"] = current["fixed_per_month"] * 12 / (base_rev / BILL_SAMPLE["n"])
    out["share_below_mean_kwh"] = sum(c["annual_kwh"] < out["sample_mean_kwh"] for c in customers) / len(customers)
    return out


DEFERRAL_BASE = DeferralCase()


def deferral_results(n_paths: int = 20_000, seed: int = 2603) -> dict:
    case = DEFERRAL_BASE
    sol = optimal_deferral(case)
    at_rating = policy_cost(case, threshold_policy(case.rating_mw))
    plan = deterministic_plan(case)
    mc_opt = simulate_policy(case, lattice_policy(sol), n_paths, seed)
    triggers = [50 + 0.5 * k for k in range(0, 21)]
    best = best_threshold(case, triggers)
    mc_best = simulate_policy(case, threshold_policy(best["trigger_mw"]), n_paths, seed)

    def summary(c: DeferralCase) -> dict:
        s = optimal_deferral(c)
        d = deterministic_plan(c)
        return {k: s[k] for k in ("optimal_expected_cost", "build_now_cost", "never_build_cost",
                                  "value_of_waiting", "build_at_year_0",
                                  "probability_built_within_horizon")} | {
            "deterministic_plan_year": d["planned_build_year"],
            "deterministic_plan_cost": d["expected_cost_under_uncertainty"],
            "value_of_flexibility": d["expected_cost_under_uncertainty"] - s["optimal_expected_cost"]}

    g = case.expected_growth_factor - 1
    sensitivities = {
        "spread_0.000": summary(symmetric_case(g, 0.0)),
        "spread_0.035_base": summary(symmetric_case(g, 0.035)),
        "spread_0.060": summary(symmetric_case(g, 0.06)),
        "discount_0.05": summary(DeferralCase(discount_rate=0.05)),
        "capital_15m": summary(DeferralCase(capital_cost=15_000_000.0)),
        "overload_500k": summary(DeferralCase(overload_cost_per_mw_year=500_000.0)),
        "initial_load_52": summary(DeferralCase(initial_load_mw=52.0)),
        "initial_load_56": summary(DeferralCase(initial_load_mw=56.0)),
    }
    certain = optimal_deferral(symmetric_case(g, 0.0))
    return {
        "case": case.__dict__,
        "annual_carrying_cost": case.annual_carrying_cost,
        "expected_growth_factor": case.expected_growth_factor,
        "breakeven_exceedance_mw": case.annual_carrying_cost / case.overload_cost_per_mw_year,
        "optimal": {k: v for k, v in sol.items() if not k.startswith("_")},
        "build_at_rating_cost": at_rating,
        "deterministic_plan": plan,
        "certainty_optimal_cost": certain["optimal_expected_cost"],
        "timing_value_under_certainty": certain["build_now_cost"] - certain["optimal_expected_cost"],
        "uncertainty_increment_to_waiting": (sol["value_of_waiting"]
                                             - (certain["build_now_cost"] - certain["optimal_expected_cost"])),
        "best_trigger_gap_to_optimal": best["expected_cost"] - sol["optimal_expected_cost"],
        "value_of_flexibility": plan["expected_cost_under_uncertainty"] - sol["optimal_expected_cost"],
        "myopic_trigger_mw": case.rating_mw + case.annual_carrying_cost / case.overload_cost_per_mw_year,
        "best_constant_trigger": best,
        "monte_carlo_optimal_policy": mc_opt,
        "monte_carlo_best_trigger": mc_best,
        "sensitivities": sensitivities,
    }


def all_results() -> dict:
    alloc = allocation_results()
    return {"synthetic_data": True,
            "allocation": alloc,
            "bills": bill_results(alloc),
            "deferral": deferral_results()}


def _compact(obj):
    if isinstance(obj, float):
        return round(obj, 6) + 0.0  # + 0.0 turns -0.0 into 0.0
    if isinstance(obj, dict):
        return {str(k): _compact(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_compact(v) for v in obj]
    return obj


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json", help="Optional output JSON path")
    args = parser.parse_args()
    result = _compact(all_results())
    result["allocation"]["base_case"].pop("allocations", None)
    rendered = json.dumps(result, indent=2, sort_keys=True)
    if args.output_json:
        with open(args.output_json, "w", encoding="utf-8") as fh:
            fh.write(rendered + "\n")
    print(rendered)


if __name__ == "__main__":
    main()
