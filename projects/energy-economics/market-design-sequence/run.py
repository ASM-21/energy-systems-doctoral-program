"""Run the five market-design steps and write CSV outputs.

Step 0 re-solves the merit-order-dispatch lab's own cases with that lab's own
code and data, then with the general clearing here, and checks they agree.
Steps 1 to 5 each add one feature. Step 4 builds its price-taker schedule with
the storage-arbitrage lab's own LP. Nothing from those labs is copied.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import sys
from pathlib import Path

import numpy as np

import market_design as md

HERE = Path(__file__).resolve().parent
MERIT_DIR = HERE.parent / "merit-order-dispatch"
STORAGE_DIR = HERE.parent / "storage-arbitrage"

BASELINE_CASES = [
    # (label, demand, carbon price, DR max, DR cost) = the cases in the merit-order lab README
    ("baseline", 1000.0, 0.0, 0.0, 1000.0),
    ("carbon_100", 1000.0, 100.0, 0.0, 1000.0),
    ("dr_200_at_50", 1000.0, 0.0, 200.0, 50.0),
    ("carbon_100_dr_200_at_80", 1000.0, 100.0, 200.0, 80.0),
]


def _import(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def load_merit_order_lab():
    return _import(MERIT_DIR / "dispatch.py", "merit_order_dispatch_lab")


def load_storage_lab():
    return _import(STORAGE_DIR / "dispatch.py", "storage_arbitrage_lab")


def baseline_units(lab=None) -> list[dict]:
    """The merit-order lab's generator CSV, read by that lab's own loader."""
    lab = lab or load_merit_order_lab()
    return [dict(u, zone="system", fixed_cost=0.0)
            for u in lab.load_generators(MERIT_DIR / "data" / "generators.csv")]


def storage_lab_solver(lab=None):
    lab = lab or load_storage_lab()

    def solve(prices, energy, power, eta_c, eta_d):
        r = lab.solve_storage(list(prices), energy_capacity_mwh=energy, power_limit_mw=power,
                              charge_efficiency=eta_c, discharge_efficiency=eta_d)
        return r["charge_mw"], r["discharge_mw"]
    return solve


def _write(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def _r(x, nd=4):
    return round(float(x), nd)


def step0(units, lab) -> list[dict]:
    rows = []
    for label, d, tau, drm, drc in BASELINE_CASES:
        ref = lab.solve_dispatch(lab.load_generators(MERIT_DIR / "data" / "generators.csv"), d,
                                 carbon_price_usd_per_tco2=tau, demand_response_max_mw=drm,
                                 demand_response_cost_usd_per_mwh=drc)
        new = md.baseline_single_hour(units, d, carbon_price=tau, dr_max_mw=drm, dr_cost=drc)
        ref_gen = np.array([g["generation_mw"] for g in ref["dispatch"]])
        rows.append({
            "case": label,
            "price_merit_order_lab": _r(ref["marginal_price_usd_per_mwh"]),
            "price_this_lab": _r(new["price"]),
            "objective_merit_order_lab": _r(ref["total_cost_usd_per_hour"]),
            "objective_this_lab": _r(new["objective_usd"]),
            "emissions_merit_order_lab": _r(ref["total_emissions_tco2_per_hour"]),
            "emissions_this_lab": _r(new["emissions_tco2"]),
            "dr_mw_merit_order_lab": _r(ref["demand_response_mw"]),
            "dr_mw_this_lab": _r(new["demand_response_mw"]),
            "max_abs_dispatch_diff_mw": _r(np.max(np.abs(ref_gen - new["generation_mw"]))),
        })
    return rows


def dispatch_changes(sweep: list[dict]) -> list[float]:
    """Carbon prices on the sweep grid at which the dispatch first differs.

    A grid point that sits exactly on a switching price is degenerate (two
    units tie), so it is skipped and the change is attributed to it only if
    the dispatch on either side differs.
    """
    rows = [r for r in sweep if not r["at_switching_price"]]
    out = []
    for prev, cur in zip(rows, rows[1:]):
        if np.max(np.abs(np.array(prev["generation_mw"]) - np.array(cur["generation_mw"]))) > 1e-6:
            between = [r["carbon_price"] for r in sweep
                       if r["at_switching_price"] and prev["carbon_price"] < r["carbon_price"] < cur["carbon_price"]]
            out.append(between[0] if between else cur["carbon_price"])
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output-dir", type=Path, default=HERE / "outputs")
    a = p.parse_args()
    out = a.output_dir
    out.mkdir(parents=True, exist_ok=True)
    params = md.load_parameters()
    merit_lab = load_merit_order_lab()
    base = baseline_units(merit_lab)
    fleet = md.load_fleet()
    days = md.load_day_types()

    # ---- Step 0
    s0 = step0(base, merit_lab)
    _write(out / "step0_benchmark.csv", s0)
    worst = max(max(abs(r["price_merit_order_lab"] - r["price_this_lab"]),
                    abs(r["objective_merit_order_lab"] - r["objective_this_lab"]),
                    r["max_abs_dispatch_diff_mw"]) for r in s0)
    print(f"Step 0  benchmark: {len(s0)} merit-order-lab cases reproduced; largest difference {worst:.1e}")

    # ---- Step 1
    sw = md.switching_prices(base)
    _write(out / "step1_switching_prices.csv", [{k: (_r(v) if isinstance(v, float) else v)
                                                for k, v in s.items()} for s in sw])
    sweep = md.carbon_sweep(base, 1000.0, np.arange(0, 151, 5, dtype=float))
    rows = []
    for r in sweep:
        row = {k: (_r(v) if isinstance(v, float) else v) for k, v in r.items()
               if k not in ("generation_mw", "inframarginal_rent_usd")}
        for u, g, rent in zip(base, r["generation_mw"], r["inframarginal_rent_usd"]):
            row[f"{u['name']}_mw"] = _r(g)
            row[f"{u['name']}_rent_usd"] = _r(rent)
        rows.append(row)
    _write(out / "step1_carbon_sweep_1000mw.csv", rows)
    grid = []
    for load in (600.0, 800.0, 950.0, 1100.0):
        for r in md.carbon_sweep(base, load, np.arange(0, 151, 5, dtype=float)):
            grid.append({"load_mw": load, "carbon_price": r["carbon_price"], "price": _r(r["price"]),
                         "marginal_unit": r["marginal_unit"], "pass_through": _r(r["pass_through"]),
                         "emissions_tco2": _r(r["emissions_tco2"])})
    _write(out / "step1_carbon_load_grid.csv", grid)
    by_tau = {r["carbon_price"]: r for r in sweep}
    changes = dispatch_changes(sweep)
    print("Step 1  carbon: switching prices " + ", ".join(
        f"{s['dirtier']}/{s['cleaner']} {s['tau_usd_per_tco2']:.2f}" for s in sw) + " USD/t")
    print(f"        at 1000 MW dispatch changes {len(changes)} time(s), at "
          + ", ".join(f"{t:.0f}" for t in changes) + f" USD/t; emissions {by_tau[0.0]['emissions_tco2']:.0f}"
          f" -> {by_tau[100.0]['emissions_tco2']:.0f} t/h; pass-through {by_tau[25.0]['pass_through']:.2f}"
          f" below and {by_tau[100.0]['pass_through']:.2f} above (USD/MWh per USD/t)")

    # ---- Step 2
    bids = md.load_demand_bids()
    cases = md.dr_compensation_cases(base, params["dr_fixed_load_mw"], bids,
                                     params["retail_energy_rate_usd_per_mwh"], params["voll_usd_per_mwh"])
    _write(out / "step2_dr_cases.csv", [
        {"case": k, "price": _r(v["price"]), "reduction_mw": _r(v["reduction_mw"]), "shed_mw": _r(v["shed_mw"]),
         "dr_payment_usd": _r(v["dr_payment_usd"]),
         "welfare_loss_vs_efficient_usd": _r(v["welfare_loss_vs_efficient_usd"]),
         **{f"{b['name']}_served_mw": _r(s) for b, s in zip(bids, v["flex_served_mw"])}}
        for k, v in cases.items()])
    rr_rows = []
    for rate in np.arange(0, 81, 5, dtype=float):
        c = md.dr_compensation_cases(base, params["dr_fixed_load_mw"], bids, rate, params["voll_usd_per_mwh"])
        rr_rows.append({"retail_rate": rate, "price_full_lmp": _r(c["full_lmp"]["price"]),
                        "reduction_full_lmp_mw": _r(c["full_lmp"]["reduction_mw"]),
                        "reduction_efficient_mw": _r(c["efficient"]["reduction_mw"]),
                        "welfare_loss_full_lmp_usd": _r(c["full_lmp"]["welfare_loss_vs_efficient_usd"]),
                        "dr_payment_full_lmp_usd": _r(c["full_lmp"]["dr_payment_usd"]),
                        "dr_payment_net_lmp_usd": _r(c["net_lmp"]["dr_payment_usd"]),
                        "welfare_loss_net_lmp_usd": _r(c["net_lmp"]["welfare_loss_vs_efficient_usd"]),
                        "degenerate_tie": c["full_lmp"]["degenerate"] or c["net_lmp"]["degenerate"]})
    _write(out / "step2_retail_rate_sensitivity.csv", rr_rows)
    e, f = cases["efficient"], cases["full_lmp"]
    print(f"Step 2  demand response at {params['dr_fixed_load_mw']:.0f} MW fixed load: no price response sheds "
          f"{cases['no_response']['shed_mw']:.0f} MW at {cases['no_response']['price']:.0f} USD/MWh; efficient bids "
          f"reduce {e['reduction_mw']:.0f} MW at {e['price']:.0f}")
    print(f"        full-price DR payment with a {params['retail_energy_rate_usd_per_mwh']:.0f} USD/MWh retail rate "
          f"reduces {f['reduction_mw']:.0f} MW, losing {f['welfare_loss_vs_efficient_usd']:,.0f} USD/h; "
          f"price minus retail rate restores the efficient result")

    # ---- Step 3
    ordc = md.design_reserve_curve("ordc", params)[0]
    _write(out / "step3_ordc_curve.csv", [{"from_mw": s["from_mw"], "to_mw": s["from_mw"] + s["mw"],
                                           "lolp": _r(s["lolp"], 6), "value_usd_per_mw_h": _r(s["value"], 2)}
                                          for s in ordc])
    revs = {d: md.annual_revenue(fleet, days, d, params) for d in md.DESIGNS}
    total_cap = sum(u["capacity"] for u in fleet)
    unit_rows, totals_rows = [], []
    for d, rv in revs.items():
        for i, name in enumerate(rv["units"]):
            unit_rows.append({"design": d, "unit": name,
                              "energy_margin_usd_per_mw_yr": _r(rv["energy_margin_per_mw_yr"][i], 0),
                              "reserve_revenue_usd_per_mw_yr": _r(rv["reserve_revenue_per_mw_yr"][i], 0),
                              "net_revenue_usd_per_mw_yr": _r(rv["net_revenue_per_mw_yr"][i], 0),
                              "fixed_cost_usd_per_mw_yr": _r(rv["fixed_cost_per_mw_yr"][i], 0),
                              "missing_money_usd_per_mw_yr": _r(rv["missing_money_per_mw_yr"][i], 0)})
        cap_price = md.capacity_price_to_retain(rv, "Unit_D")
        t = rv["totals"]
        totals_rows.append({
            "design": d,
            "consumer_energy_musd": _r(t["consumer_energy_usd"] / 1e6, 2),
            "consumer_reserve_musd": _r(t["consumer_reserve_usd"] / 1e6, 2),
            "capacity_price_to_retain_peaker_usd_per_mw_yr": _r(cap_price, 0),
            "capacity_payments_musd": _r(cap_price * total_cap / 1e6, 2),
            "consumer_total_musd": _r((t["consumer_energy_usd"] + t["consumer_reserve_usd"]
                                       + cap_price * total_cap) / 1e6, 2),
            "production_cost_musd": _r(t["production_cost_usd"] / 1e6, 2),
            "scarcity_hours": _r(t["scarcity_hours"], 0),
            "shed_mwh": _r(t["shed_mwh"], 1),
            "max_price": _r(t["max_price"], 0),
        })
    totals = [r["consumer_total_musd"] for r in totals_rows]
    spread = max(totals) - min(totals)
    _write(out / "step3_revenue_by_unit.csv", unit_rows)
    _write(out / "step3_design_totals.csv", totals_rows)
    sens = []
    for voll in (2000.0, 5000.0, 9000.0):
        for scale in (1.00, 1.02, 1.04):
            pv = dict(params, voll_usd_per_mwh=voll)
            for d in md.DESIGNS:
                rv = md.annual_revenue(fleet, days, d, pv, load_scale={"peak": scale})
                i = rv["units"].index("Unit_D")
                sens.append({"voll": voll, "peak_day_load_scale": scale, "design": d,
                             "peaker_net_revenue_usd_per_mw_yr": _r(rv["net_revenue_per_mw_yr"][i], 0),
                             "peaker_missing_money_usd_per_mw_yr": _r(rv["missing_money_per_mw_yr"][i], 0),
                             "shed_mwh": _r(rv["totals"]["shed_mwh"], 1),
                             "scarcity_hours": _r(rv["totals"]["scarcity_hours"], 0)})
    _write(out / "step3_sensitivity.csv", sens)
    print("Step 3  peaker (Unit_D) net revenue vs fixed cost "
          f"{revs['ordc']['fixed_cost_per_mw_yr'][3]:,.0f} USD/MW-yr:")
    for row in totals_rows:
        rv = revs[row["design"]]
        print(f"        {row['design']:<22} {rv['net_revenue_per_mw_yr'][3]:>9,.0f}  capacity price to retain "
              f"{row['capacity_price_to_retain_peaker_usd_per_mw_yr']:>7,.0f}  consumer total "
              f"{row['consumer_total_musd']:>8,.2f} MUSD/yr")
    print(f"        consumer totals differ by {spread:.2f} MUSD/yr across designs: the scarcity rent and the"
          f" capacity payment are the same money by different routes in this model")

    # ---- Step 4
    solver = storage_lab_solver()
    srows, hourly = [], []
    for name, d in days.items():
        s = md.storage_price_effect(fleet, d["load_mw"], params, price_taker_solver=solver)
        srows.append({"day_type": name, "weight_days": d["weight_days"],
                      "price_taker_estimate_usd": _r(s["estimate_usd"], 0),
                      "price_taker_executed_usd": _r(s["executed_usd"], 0),
                      "cleared_revenue_usd": _r(s["cleared_usd"], 0),
                      "system_saving_usd": _r(s["system_saving_usd"], 0),
                      "consumer_saving_usd": _r(s["consumer_saving_usd"], 0),
                      "max_price_without_storage": _r(s["prices_without_storage"].max(), 2),
                      "max_price_with_storage": _r(s["prices_cleared"].max(), 2)})
        for t in range(len(d["load_mw"])):
            hourly.append({"day_type": name, "hour": t, "load_mw": d["load_mw"][t],
                           "price_without_storage": _r(s["prices_without_storage"][t], 2),
                           "price_taker_net_mw": _r(s["price_taker_discharge"][t] - s["price_taker_charge"][t], 2),
                           "price_executed": _r(s["prices_executed"][t], 2),
                           "cleared_net_mw": _r(s["cleared_discharge"][t] - s["cleared_charge"][t], 2),
                           "price_cleared": _r(s["prices_cleared"][t], 2)})
    _write(out / "step4_storage_summary.csv", srows)
    peak_load = days["peak"]["load_mw"]
    size_rows = []
    for power in (0.0, 10.0, 25.0, 50.0, 100.0, 200.0):
        pv = dict(params, battery_power_mw=power, battery_energy_mwh=4.0 * power)
        if power == 0.0:
            size_rows.append({"battery_power_mw": 0.0, "battery_energy_mwh": 0.0,
                              "price_taker_estimate_usd": 0.0, "price_taker_executed_usd": 0.0,
                              "cleared_revenue_usd": 0.0, "system_saving_usd": 0.0,
                              "max_price_with_storage": _r(md.clear_market(
                                  fleet, peak_load, shed_price=params["voll_usd_per_mwh"],
                                  reserve_segments=md.design_reserve_curve("ordc", params)[0])["lmp"]["system"].max(), 2)})
            continue
        s = md.storage_price_effect(fleet, peak_load, pv, price_taker_solver=solver)
        size_rows.append({"battery_power_mw": power, "battery_energy_mwh": 4.0 * power,
                          "price_taker_estimate_usd": _r(s["estimate_usd"], 0),
                          "price_taker_executed_usd": _r(s["executed_usd"], 0),
                          "cleared_revenue_usd": _r(s["cleared_usd"], 0),
                          "system_saving_usd": _r(s["system_saving_usd"], 0),
                          "max_price_with_storage": _r(s["prices_cleared"].max(), 2)})
    _write(out / "step4_battery_size_sensitivity.csv", size_rows)
    _write(out / "step4_storage_hourly.csv", hourly)
    pk = next(r for r in srows if r["day_type"] == "peak")
    print(f"Step 4  storage, peak day under the ORDC: price-taker estimate {pk['price_taker_estimate_usd']:,.0f} USD; "
          f"same schedule executed {pk['price_taker_executed_usd']:,.0f}; cleared {pk['cleared_revenue_usd']:,.0f}")
    print(f"        system saving {pk['system_saving_usd']:,.0f} USD; peak price "
          f"{pk['max_price_without_storage']:,.0f} -> {pk['max_price_with_storage']:,.0f} USD/MWh")
    print("        cleared revenue by battery size (MW): " + ", ".join(
        f"{r['battery_power_mw']:.0f}: {r['cleared_revenue_usd']:,.0f}" for r in size_rows) + " USD/day")

    # ---- Step 5
    wl, el, lim = (params["two_zone_west_load_mw"], params["two_zone_east_load_mw"],
                   params["two_zone_line_limit_mw"])
    z = md.two_zone_carbon_sweep(fleet, wl, el, lim, np.arange(0, 151, 5, dtype=float))
    sw_fleet = [s["tau_usd_per_tco2"] for s in md.switching_prices(fleet)]
    zrows = []
    for r in z:
        row = {k: (_r(v) if isinstance(v, float) else v) for k, v in r.items() if k != "generation_mw"}
        row["at_switching_price"] = any(abs(r["carbon_price"] - s) < 1e-9 for s in sw_fleet)
        for u, g in zip(fleet, r["generation_mw"]):
            row[f"{u['name']}_mw"] = _r(g)
        zrows.append(row)
    _write(out / "step5_two_zone_carbon_sweep.csv", zrows)
    lgrid = []
    for limit in (0.0, 100.0, 250.0, 400.0, 600.0):
        for r in md.two_zone_carbon_sweep(fleet, wl, el, limit, (0.0, 25.0, 100.0)):
            lgrid.append({"line_limit_mw": limit, "carbon_price": r["carbon_price"],
                          "price_West": _r(r["price_West"]), "price_East": _r(r["price_East"]),
                          "flow_mw": _r(r["flow_mw"]), "congestion_rent_usd": _r(r["congestion_rent_usd"]),
                          "emissions_tco2": _r(r["emissions_tco2"])})
    _write(out / "step5_line_limit_grid.csv", lgrid)
    zt = {r["carbon_price"]: r for r in z}
    clean = [r for r in z if not any(abs(r["carbon_price"] - s_) < 1e-9 for s_ in sw_fleet)]
    unbound = next(r["carbon_price"] for r in clean if not r["line_binding"])
    last_bound = max(r["carbon_price"] for r in clean if r["line_binding"] and r["carbon_price"] < unbound)
    print(f"Step 5  two zones ({lim:.0f} MW line): at 0 USD/t West {zt[0.0]['price_West']:.0f} / East "
          f"{zt[0.0]['price_East']:.0f} USD/MWh, congestion rent {zt[0.0]['congestion_rent_usd']:,.0f} USD/h; "
          f"at 25 USD/t rent {zt[25.0]['congestion_rent_usd']:,.0f}; the line stops binding between {last_bound:.0f} "
          f"and {unbound:.0f} USD/t (100 USD/t: {zt[100.0]['flow_mw']:.0f} MW)")
    print(f"Outputs: {out}")


if __name__ == "__main__":
    main()
