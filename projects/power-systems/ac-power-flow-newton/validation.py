"""Validation and convergence limits for the matched screen-versus-AC check.

This module answers three questions that the Y1-01 acceptance review asks of
the power-flow lab, using only the synthetic cases already in the repository:

1. **Independent balance check.** Does the converged Newton solution satisfy
   nodal power balance when the balance is recomputed branch by branch from
   the pi-equivalent formulas, rather than from the admittance matrix the
   solver used?
2. **Screen error envelope.** On the matched feeder, how large is the
   first-order screen's voltage error against full AC, over the whole DER
   sweep and over the part of the sweep where AC voltages are inside the
   screening band, and on which side does the screen err?
3. **Convergence boundary.** How far beyond the hosting-capacity answer does
   Newton-Raphson from a flat start keep converging, and what do the voltages
   look like there? Convergence is a numerical property; it is not evidence
   that an operating point is physically acceptable.

All inputs are synthetic teaching data. Nothing here is a utility study.
"""
from __future__ import annotations

import argparse
import json
from dataclasses import replace
from pathlib import Path

import numpy as np

import acpf
import run

FEEDER_DATA = run.FEEDER_DIR / "data"


# ---------------------------------------------------------------------------
# 1. Independent nodal balance
# ---------------------------------------------------------------------------

def nodal_balance_residual(result: dict, buses: list[acpf.Bus], branches: list[acpf.Branch]) -> dict:
    """Recompute each bus's net injection as the sum of its branch-end flows
    (from ``acpf.branch_flows``, which uses per-branch pi formulas, not Ybus)
    and compare it with (a) the solver's Ybus injection and (b) the specified
    injection: P at PV and PQ buses, Q at PQ buses."""
    idx = {b.bus_id: i for i, b in enumerate(buses)}
    flows = acpf.branch_flows(result, buses, branches)
    s_branch = np.zeros(len(buses), dtype=complex)
    for f in flows:
        s_branch[idx[f["from_bus"]]] += complex(f["p_from"], f["q_from"])
        s_branch[idx[f["to_bus"]]] += complex(f["p_to"], f["q_to"])
    vs_ybus = float(np.max(np.abs(s_branch - result["s_injection"])))
    spec = []
    for i, b in enumerate(buses):
        if b.kind != "slack":
            spec.append(abs(s_branch[i].real - (b.p_gen - b.p_load)))
        if b.kind == "pq":
            spec.append(abs(s_branch[i].imag - (-b.q_load)))
    return {
        "max_abs_branch_vs_ybus_pu": vs_ybus,
        "max_abs_branch_vs_specified_pu": float(max(spec)) if spec else 0.0,
        "loss_from_branches_pu": float(sum(f["loss_p"] for f in flows)),
        "loss_from_injections_pu": float(result["losses"].real),
    }


# ---------------------------------------------------------------------------
# 2. Screen-versus-AC error envelope on the matched feeder
# ---------------------------------------------------------------------------

def screen_error_envelope(v_base_kv: float, max_kw: float = 3000, step_kw: float = 50,
                          v_min: float = 0.95, v_max: float = 1.05, der_bus: int = 4,
                          der_kvar_per_kw: float = 0.0) -> dict:
    rows = run.part_b(der_bus, max_kw, step_kw, v_min, v_max, v_base_kv, der_kvar_per_kw)
    conv = [r for r in rows if r["ac_converged"]]
    max_err = [r["screen_max_v"] - r["ac_max_v"] for r in conv]
    min_err = [r["screen_min_v"] - r["ac_min_v"] for r in conv]
    in_band = [r for r in conv if v_min - 1e-12 <= r["ac_min_v"] and r["ac_max_v"] <= v_max + 1e-12]
    in_band_err = [abs(r["screen_max_v"] - r["ac_max_v"]) for r in in_band]
    exporting = [r for r in conv if r["der_kw"] > 0]
    return {
        "v_base_kv": v_base_kv,
        "der_kvar_per_kw": der_kvar_per_kw,
        "points": len(rows),
        "ac_converged_points": len(conv),
        "max_abs_max_v_error_pu": float(max(abs(e) for e in max_err)),
        "max_abs_min_v_error_pu": float(max(abs(e) for e in min_err)),
        "max_abs_max_v_error_in_band_pu": float(max(in_band_err)) if in_band_err else None,
        "in_band_points": len(in_band),
        "screen_never_below_ac_max_v": all(
            r["screen_max_v"] >= r["ac_max_v"] - 1e-12 for r in exporting),
        "first_failure_screen_kw": run.first_failure(rows, "screen_ok"),
        "first_failure_ac_kw": run.first_failure(rows, "ac_ok"),
        "max_ac_iterations": max(
            acpf.feeder_ac_snapshot(FEEDER_DATA, der_bus, r["der_kw"], v_min, v_max,
                                    v_base_kv=v_base_kv,
                                    der_kvar=der_kvar_per_kw * r["der_kw"])["iterations"]
            for r in conv),
    }


# ---------------------------------------------------------------------------
# 3. Convergence boundary
# ---------------------------------------------------------------------------

def _converges(buses, branches) -> tuple[bool, dict]:
    res = acpf.newton_raphson(buses, branches)
    return res["converged"], res


def _locate_boundary(converges_at, coarse_step: float, resolution: float, limit: float) -> dict:
    """Scan upward in ``coarse_step`` until the first failure (or ``limit``),
    then bisect between the last success and the first failure down to
    ``resolution``. Convergence need not be monotone in the scanned quantity,
    so this locates *a* boundary on the scanned path; it does not prove that
    every smaller value converges."""
    last_ok, x = 0.0, coarse_step
    while x <= limit + 1e-9:
        if not converges_at(x):
            break
        last_ok, x = x, x + coarse_step
    else:
        return {"last_converged": last_ok, "first_failed": None, "limit": limit,
                "coarse_last_ok": last_ok, "coarse_first_fail": None}
    coarse = {"coarse_last_ok": last_ok, "coarse_first_fail": x}
    lo, hi = last_ok, x
    while hi - lo > resolution:
        mid = 0.5 * (lo + hi)
        if converges_at(mid):
            lo = mid
        else:
            hi = mid
    return {"last_converged": lo, "first_failed": hi, "limit": limit, **coarse}


def der_convergence_boundary(v_base_kv: float, der_bus: int = 4, coarse_step_kw: float = 1000,
                             resolution_kw: float = 10, limit_kw: float = 500_000,
                             probe_points: int = 21) -> dict:
    def ok(kw: float) -> bool:
        return _converges(*acpf.feeder_case(FEEDER_DATA, der_bus, kw, v_base_kv=v_base_kv))[0]

    out = _locate_boundary(ok, coarse_step_kw, resolution_kw, limit_kw)
    snap = acpf.feeder_ac_snapshot(FEEDER_DATA, der_bus, out["coarse_last_ok"], v_base_kv=v_base_kv)
    # Probe the last coarse interval evenly: near the limit Newton from a flat
    # start can fail intermittently or land on a second, low-voltage solution.
    probe_ok, probe_low = 0, 0
    if out["coarse_first_fail"] is not None:
        a, b = out["coarse_last_ok"], out["coarse_first_fail"]
        for k in range(probe_points):
            s = acpf.feeder_ac_snapshot(FEEDER_DATA, der_bus, a + (b - a) * k / (probe_points - 1),
                                        v_base_kv=v_base_kv)
            if s["converged"]:
                probe_ok += 1
                probe_low += s["min_v"] < 0.9
    out.update({
        "probe_points": probe_points,
        "probe_converged": probe_ok,
        "probe_low_voltage_solutions": probe_low,
        "v_base_kv": v_base_kv,
        "quantity": "DER export at bus %d, kW" % der_bus,
        "iterations_at_coarse_last_ok": snap["iterations"],
        "max_v_at_coarse_last_ok_pu": snap["max_v"],
        "losses_kw_at_coarse_last_ok": snap["losses_kw"],
    })
    return out


def load_convergence_boundary(v_base_kv: float, coarse_step: float = 1.0, resolution: float = 0.01,
                              limit: float = 1000.0) -> dict:
    """Scale every feeder load (P and Q together, no DER) until Newton fails:
    an approximate loadability limit of the synthetic feeder."""
    base_buses, branches = acpf.feeder_case(FEEDER_DATA, 4, 0.0, v_base_kv=v_base_kv)

    def scaled(k: float):
        return [replace(b, p_load=b.p_load * k, q_load=b.q_load * k) for b in base_buses]

    out = _locate_boundary(lambda k: _converges(scaled(k), branches)[0], coarse_step, resolution, limit)
    ok, res = _converges(scaled(out["last_converged"]), branches)
    out.update({
        "v_base_kv": v_base_kv,
        "quantity": "multiple of the base load snapshot",
        "iterations_at_last_converged": res["iterations"],
        "min_v_at_last_converged_pu": float(np.min(res["vm"])),
    })
    return out


def run_all(output_dir: Path | None = None) -> dict:
    buses, branches = acpf.load_case(Path(__file__).resolve().parent / "data")
    nr = acpf.newton_raphson(buses, branches)
    feeder_buses, feeder_branches = acpf.feeder_case(FEEDER_DATA, 4, 900, v_base_kv=12.47)
    feeder_nr = acpf.newton_raphson(feeder_buses, feeder_branches)
    summary = {
        "note": "Synthetic teaching cases only; not a utility study.",
        "nodal_balance_transmission_case": nodal_balance_residual(nr, buses, branches),
        "nodal_balance_feeder_900kw_12_47kv": nodal_balance_residual(feeder_nr, feeder_buses, feeder_branches),
        "screen_error_envelopes": [
            screen_error_envelope(12.47, step_kw=10),
            screen_error_envelope(4.16, step_kw=10),
            screen_error_envelope(12.47, step_kw=10, der_kvar_per_kw=-0.3),
            screen_error_envelope(4.16, step_kw=10, der_kvar_per_kw=-0.3),
        ],
        "der_convergence_boundaries": [der_convergence_boundary(12.47), der_convergence_boundary(4.16)],
        "load_convergence_boundaries": [load_convergence_boundary(12.47), load_convergence_boundary(4.16)],
    }
    if output_dir is not None:
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "validation_summary.json").write_text(
            json.dumps(summary, indent=2, default=float) + "\n", encoding="utf-8")
    return summary


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent / "outputs")
    a = p.parse_args()
    s = run_all(a.output_dir)
    for key in ("nodal_balance_transmission_case", "nodal_balance_feeder_900kw_12_47kv"):
        b = s[key]
        print(f"{key}: branch-sum vs Ybus {b['max_abs_branch_vs_ybus_pu']:.1e} pu, "
              f"vs specified {b['max_abs_branch_vs_specified_pu']:.1e} pu")
    for e in s["screen_error_envelopes"]:
        band = e["max_abs_max_v_error_in_band_pu"]
        print(f"envelope {e['v_base_kv']} kV, DER {e['der_kvar_per_kw']:+.1f} kvar/kW: "
              f"max-V error {e['max_abs_max_v_error_pu']:.4f} pu over sweep, "
              f"{band:.4f} pu inside band ({e['in_band_points']} pts); "
              f"min-V error {e['max_abs_min_v_error_pu']:.4f} pu; "
              f"screen >= AC on max V: {e['screen_never_below_ac_max_v']}; "
              f"first failure screen {e['first_failure_screen_kw']} kW, AC {e['first_failure_ac_kw']} kW; "
              f"max NR iterations {e['max_ac_iterations']}")
    for c in s["der_convergence_boundaries"]:
        print(f"DER boundary {c['v_base_kv']} kV: 1 MW scan converges through {c['coarse_last_ok']:.0f} kW "
              f"(max V {c['max_v_at_coarse_last_ok_pu']:.3f} pu, {c['iterations_at_coarse_last_ok']} iterations), "
              f"fails at {c['coarse_first_fail']:.0f} kW; bisection bracket {c['last_converged']:.0f} to "
              f"{c['first_failed']:.0f} kW; probe of the last interval: {c['probe_converged']} of "
              f"{c['probe_points']} converge, {c['probe_low_voltage_solutions']} on a low-voltage solution")
    for c in s["load_convergence_boundaries"]:
        print(f"Load boundary {c['v_base_kv']} kV: converges to {c['last_converged']:.2f} x base load, "
              f"fails by {c['first_failed']:.2f} x; min V {c['min_v_at_last_converged_pu']:.3f} pu, "
              f"{c['iterations_at_last_converged']} iterations")
    print(f"Output: {a.output_dir / 'validation_summary.json'}")


if __name__ == "__main__":
    main()
