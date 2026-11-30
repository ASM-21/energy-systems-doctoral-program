"""Run both parts of the lab and write CSV outputs.

Part A: Newton-Raphson on the synthetic three-bus transmission case, checked
against Gauss-Seidel and compared with the lossless DC approximation.

Part B: the same synthetic feeder that radial-der-hosting-capacity screens,
solved with full AC power flow across a DER sweep, so the first-order screen's
error and its hosting-capacity answer can be checked on a matched network.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import sys
from pathlib import Path

import numpy as np

import acpf

HERE = Path(__file__).resolve().parent
FEEDER_DIR = HERE.parent / "radial-der-hosting-capacity"


def load_screen():
    """Import the first-order screen from its own project without copying it."""
    spec = importlib.util.spec_from_file_location("feeder_screen", FEEDER_DIR / "feeder.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def part_a(data_dir: Path, base_mva: float) -> dict:
    buses, branches = acpf.load_case(data_dir, base_mva)
    nr = acpf.newton_raphson(buses, branches)
    gs = acpf.gauss_seidel(buses, branches)
    dc = acpf.dc_angles_deg(buses, branches)
    return {
        "buses": buses,
        "branches": branches,
        "nr": nr,
        "gs": gs,
        "dc_deg": dc,
        "flows": acpf.branch_flows(nr, buses, branches),
        "nr_vs_gs_max_abs": float(np.max(np.abs(nr["v"] - gs["v"]))),
    }


def part_b(der_bus: int, max_kw: float, step_kw: float, v_min: float, v_max: float,
           v_base_kv: float, der_kvar_per_kw: float = 0.0) -> list[dict]:
    screen = load_screen()
    sb, sl = screen.read_inputs(FEEDER_DIR / "data")
    rows = []
    kw = 0.0
    while kw <= max_kw + 1e-9:
        lin = screen.solve_feeder(sb, sl, der_bus, kw, v_base_kv=v_base_kv,
                                  v_min_pu=v_min, v_max_pu=v_max)
        ac = acpf.feeder_ac_snapshot(FEEDER_DIR / "data", der_bus, kw, v_min, v_max,
                                     v_base_kv=v_base_kv, der_kvar=der_kvar_per_kw * kw)
        rows.append({
            "der_kw": kw,
            "screen_max_v": lin["maximum_voltage_pu"],
            "screen_min_v": lin["minimum_voltage_pu"],
            "screen_ok": lin["within_screening_limits"],
            "ac_converged": ac["converged"],
            "ac_max_v": ac.get("max_v"),
            "ac_min_v": ac.get("min_v"),
            "ac_losses_kw": ac.get("losses_kw"),
            "ac_ok": ac.get("voltage_ok", False) and ac.get("thermal_ok", False),
            "max_v_error_pu": (lin["maximum_voltage_pu"] - ac["max_v"]) if ac["converged"] else None,
        })
        kw += step_kw
    return rows


def first_failure(rows: list[dict], key: str):
    return next((r["der_kw"] for r in rows if not r[key]), None)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", type=Path, default=HERE / "data")
    p.add_argument("--output-dir", type=Path, default=HERE / "outputs")
    p.add_argument("--base-mva", type=float, default=100.0)
    p.add_argument("--der-bus", type=int, default=4)
    p.add_argument("--sweep-max-kw", type=float, default=3000)
    p.add_argument("--step-kw", type=float, default=50)
    p.add_argument("--v-min-pu", type=float, default=0.95)
    p.add_argument("--v-max-pu", type=float, default=1.05)
    p.add_argument("--v-base-kv", type=float, default=12.47)
    p.add_argument("--der-kvar-per-kw", type=float, default=0.0,
                   help="reactive injection per kW of DER; negative absorbs (e.g. -0.2)")
    a = p.parse_args()
    a.output_dir.mkdir(parents=True, exist_ok=True)

    A = part_a(a.data_dir, a.base_mva)
    with (a.output_dir / "part_a_buses.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["bus_id", "vm_pu", "va_deg_ac", "va_deg_dc", "p_inj_mw", "q_inj_mvar"])
        for i, bid in enumerate(A["nr"]["bus_ids"]):
            s = A["nr"]["s_injection"][i] * a.base_mva
            w.writerow([bid, f"{A['nr']['vm'][i]:.6f}", f"{A['nr']['va_deg'][i]:.4f}",
                        f"{A['dc_deg'][i]:.4f}", f"{s.real:.4f}", f"{s.imag:.4f}"])
    print(f"Part A: Newton converged={A['nr']['converged']} in {A['nr']['iterations']} iterations; "
          f"mismatch history {', '.join(f'{m:.1e}' for m in A['nr']['mismatch_history'])}")
    print(f"        Gauss-Seidel took {A['gs']['iterations']} iterations; max |V| difference {A['nr_vs_gs_max_abs']:.1e} pu")
    print(f"        losses {A['nr']['losses'].real * a.base_mva:.3f} MW; "
          f"largest DC angle error {np.max(np.abs(A['dc_deg'] - A['nr']['va_deg'])):.3f} deg")

    B = part_b(a.der_bus, a.sweep_max_kw, a.step_kw, a.v_min_pu, a.v_max_pu,
               a.v_base_kv, a.der_kvar_per_kw)
    with (a.output_dir / "part_b_feeder_sweep.csv").open("w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(B[0]))
        w.writeheader()
        w.writerows(B)
    s_fail, ac_fail = first_failure(B, "screen_ok"), first_failure(B, "ac_ok")
    worst = max(abs(r["max_v_error_pu"]) for r in B if r["max_v_error_pu"] is not None)
    print(f"Part B: first violation, first-order screen: {s_fail} kW; full AC: {ac_fail} kW "
          f"(DER at bus {a.der_bus}, {a.step_kw:g} kW steps)")
    print(f"        largest screen-vs-AC max-voltage error over the sweep: {worst:.4f} pu")
    print(f"Outputs: {a.output_dir}")


if __name__ == "__main__":
    main()
