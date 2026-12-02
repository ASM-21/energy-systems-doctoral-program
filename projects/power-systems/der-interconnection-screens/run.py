"""Run all four interconnection screens on the synthetic radial feeder at two
voltage bases and write CSV tables.

    python run.py                       # default: 12.47 kV and 4.16 kV, DER at bus 4
    python run.py --step-kw 5 --output-dir /tmp/screens
"""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import screens as S

HERE = Path(__file__).resolve().parent


def _fmt(v, nd=2, key=""):
    if key.startswith("v_"):
        nd = 4
    if v is None:
        return "not reached"
    if isinstance(v, bool):
        return "pass" if v else "FAIL"
    if isinstance(v, float):
        return f"{v:.{nd}f}"
    return str(v)


def _table(title: str, rows: list[dict]) -> None:
    print(f"\n{title}")
    keys = list(rows[0])
    widths = [max(len(k), *(len(_fmt(r[k], key=k)) for r in rows)) for k in keys]
    print("  " + " | ".join(k.ljust(w) for k, w in zip(keys, widths)))
    print("  " + "-+-".join("-" * w for w in widths))
    for r in rows:
        print("  " + " | ".join(_fmt(r[k], key=k).ljust(w) for k, w in zip(keys, widths)))


def _write(path: Path, rows: list[dict]) -> None:
    with path.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def fault_table(inputs: dict, bases: list[float], proposed_kva: float) -> list[dict]:
    rows = []
    for kv in bases:
        for tech in ("inverter", "synchronous"):
            r = S.fault_study(kv, inputs, proposed_kva, tech)
            by_bus = {b["bus"]: b for b in r["buses"]}
            dev = {d["name"]: d for d in r["devices"]}
            limit = S.max_kva_passing_fault_screen(kv, inputs, tech)
            low = (S.max_kva_passing_fault_screen(kv, inputs, tech, inputs["der"]["inverter_fault_multiple_low"])
                   if tech == "inverter" else limit)
            rows.append({
                "kv": kv, "der": tech, "der_kva": proposed_kva,
                "i_rated_a": 1000 * r["i_rated_ka"],
                "sub_bus_ka": by_bus[1]["fault_ka_no_der"],
                "sub_bus_change_pct": by_bus[1]["change_pct"],
                "pcc_ka": by_bus[r["der_bus"]]["fault_ka_no_der"],
                "pcc_change_pct": by_bus[r["der_bus"]]["change_pct"],
                "der_share_of_pcc_pct": 100 * r["pcc_contribution_ratio"],
                "screen_10pct": bool(r["passes_fault_screen"]),
                "bkr_change_fault_bus3_pct": dev["SUB-BKR"]["change_pct_by_fault"][3],
                "f3_change_pct": dev["F3"]["max_change_pct"],
                "f4_backfeed_a": 1000 * dev["F4"]["reverse_ka"],
                "duty_ok": all(d["duty_ok"] for d in r["devices"]),
                "max_kva_10pct": limit,
                "max_kva_10pct_m1p1": low,
            })
    return rows


def rvc_table(inputs: dict, bases: list[float], load_scale: float, levels: list[float]) -> list[dict]:
    rows = []
    for kv in bases:
        for mode in ("unity", "volt_var"):
            for kw in levels:
                r = S.rapid_voltage_change(kw, kv, inputs, mode, load_scale)
                rows.append({
                    "kv": kv, "mode": mode, "der_kw": kw, "der_kvar": r["der_kvar"],
                    "v_before": r["v_before"], "v_after": r["v_after"],
                    "rvc_pct": r["rvc_pct"],
                    f"limit_{inputs['thresholds']['rvc_limit_pct']:g}pct": bool(r["passes"]),
                    f"limit_{inputs['thresholds']['rvc_limit_pct_alternate']:g}pct": bool(r["passes_alternate"]),
                })
    return rows


def hosting_table(inputs: dict, bases: list[float], loads: dict, step_kw: float) -> list[dict]:
    rows = []
    for kv in bases:
        for label, scale in loads.items():
            hc = {m: S.hosting_capacity(kv, inputs, m, scale, step_kw) for m in ("unity", "volt_var")}
            for m in ("unity", "volt_var"):
                h = hc[m]
                q = gain = None
                if m == "volt_var" and h["steady_state"]:
                    q = S.snapshot(h["steady_state"], kv, inputs, m, scale)
                    gain = S.volt_var_loop_gain(h["steady_state"], kv, inputs, scale)["loop_gain"]
                rows.append({
                    "kv": kv, "load": label, "mode": m,
                    "voltage_kw": h["voltage"], "thermal_kw": h["thermal"],
                    "steady_state_kw": h["steady_state"],
                    "gain_vs_unity_kw": (None if h["steady_state"] is None or hc["unity"]["steady_state"] is None
                                         else h["steady_state"] - hc["unity"]["steady_state"]),
                    "rvc3_kw": h["rvc"], "rvc5_kw": h["rvc_alt"],
                    "kvar_at_hc": (q["der_kvar"] if q else 0.0),
                    "outer_iter_at_hc": (q["outer_iterations"] if q else 0),
                    "loop_gain_at_hc": (gain if gain is not None else 0.0),
                })
    return rows


def penetration_table(inputs: dict, bases: list[float], fractions: list[float], step_kw: float) -> list[dict]:
    th = inputs["thresholds"]
    peak = S.peak_load_kw()
    rows = []
    for frac in fractions:
        screens = S.penetration_screens(0.0, peak, frac * peak, th["peak_load_penetration_fraction"],
                                        th["minimum_load_penetration_fraction"])
        row = {"min_load_fraction": frac, "min_load_kw": frac * peak,
               "rule_15pct_peak_kw": screens["peak_limit_kw"],
               "rule_100pct_min_kw": screens["minimum_limit_kw"]}
        for kv in bases:
            onset = S.reverse_flow_onset_kw(kv, inputs, frac)
            row[f"reverse_flow_onset_kw_{kv:g}kv"] = onset
        onset_min = min(row[f"reverse_flow_onset_kw_{kv:g}kv"] for kv in bases)
        row["rule_15pct_avoids_reverse_flow"] = screens["peak_limit_kw"] <= onset_min
        # Technical limits on the weakest base, for comparison with both rules.
        weak = min(bases)
        hc = S.hosting_capacity(weak, inputs, "unity", frac, step_kw)
        row[f"steady_state_hc_kw_{weak:g}kv"] = hc["steady_state"]
        row[f"rvc3_hc_kw_{weak:g}kv"] = hc["rvc"]
        rows.append(row)
    return rows


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--inputs", type=Path, default=HERE / "data" / "screen_inputs.json")
    p.add_argument("--output-dir", type=Path, default=HERE / "outputs")
    p.add_argument("--bases-kv", type=float, nargs="+", default=[12.47, 4.16])
    p.add_argument("--proposed-kva", type=float, default=500.0)
    p.add_argument("--step-kw", type=float, default=10.0)
    a = p.parse_args(argv)
    inputs = S.load_inputs(a.inputs)
    a.output_dir.mkdir(parents=True, exist_ok=True)
    minimum = inputs["loads"]["minimum_daytime_load_fraction_of_peak"]
    th = inputs["thresholds"]

    t1 = fault_table(inputs, a.bases_kv, a.proposed_kva)
    _table(f"Screen 1. Three-phase fault contribution, {a.proposed_kva:g} kVA DER at bus {inputs['der']['bus']}, "
           f"threshold {100 * th['fault_contribution_fraction']:g}% of available fault current at the PCC", t1)
    _write(a.output_dir / "screen1_fault_contribution.csv", t1)

    t2 = rvc_table(inputs, a.bases_kv, minimum, [100.0, 300.0, 500.0, 700.0])
    _table(f"Screen 2. Rapid voltage change at the PCC on sudden loss of DER output "
           f"(minimum load, {100 * minimum:g}% of peak; source EMF held)", t2)
    _write(a.output_dir / "screen2_rapid_voltage_change.csv", t2)

    t3 = penetration_table(inputs, a.bases_kv, [0.05, 0.10, 0.15, 0.20, 0.25, 0.40], a.step_kw)
    _table("Screen 3. Penetration rules versus AC reverse-flow onset at the substation (unity pf)", t3)
    _write(a.output_dir / "screen3_penetration_reverse_flow.csv", t3)

    t4 = hosting_table(inputs, a.bases_kv, {"peak": 1.0, "minimum": minimum}, a.step_kw)
    _table(f"Screen 4. Hosting capacity, unity pf versus IEEE 1547 Category B volt-var ({a.step_kw:g} kW grid)", t4)
    _write(a.output_dir / "screen4_volt_var_hosting.csv", t4)
    print(f"\nOutputs: {a.output_dir}")


if __name__ == "__main__":
    main()
