"""Distribution DER interconnection screens beyond steady-state voltage and
thermal limits, on the repository's synthetic radial feeder.

Screens
-------
1. Short-circuit contribution: inverter-based (current-limited) versus
   synchronous (voltage behind subtransient reactance) DER, bolted
   three-phase faults, fault current at every bus and through every
   protective device, and a DER-contribution-versus-available-fault-current
   threshold.
2. Rapid voltage change (RVC): the voltage step at the point of common
   coupling (PCC) when the DER's full output is lost suddenly, from two AC
   power-flow solutions with the source EMF held (no regulator action yet).
3. Penetration and reverse power flow: the 15% of peak load screen, the 100%
   of minimum load screen, and the AC DER level at which real power first
   flows back through the substation.
4. Volt-var: the IEEE 1547-2018 Category B default curve solved inside the AC
   power flow by a damped fixed-point iteration, and the hosting capacity it
   recovers relative to unity power factor.

Conventions
-----------
* Balanced positive-sequence, per unit on ``s_base_mva`` (default 1 MVA) and
  the feeder's line-to-line kV. Current base I_b = S_b / (sqrt(3) V_b).
* Power injections are generation minus load. DER reactive power Q > 0
  injects (raises voltage); Q < 0 absorbs.
* Fault currents are reported in kA. Prefault voltage is the source EMF
  (1.0 pu) everywhere and load current is neglected.

The feeder data and AC solver are imported from their own projects
(``radial-der-hosting-capacity/feeder.py`` and
``ac-power-flow-newton/acpf.py``), so every screen runs on exactly the
network the earlier labs use.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from dataclasses import replace
from math import isfinite, sqrt
from pathlib import Path
from typing import Callable

import numpy as np

HERE = Path(__file__).resolve().parent
POWER_SYSTEMS = HERE.parent
FEEDER_PROJECT = POWER_SYSTEMS / "radial-der-hosting-capacity"
FEEDER_DATA = FEEDER_PROJECT / "data"
ACPF_PROJECT = POWER_SYSTEMS / "ac-power-flow-newton"


def _import(name: str, path: Path):
    """Import a sibling project's module without copying it. Registering in
    ``sys.modules`` before execution lets its dataclasses resolve."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


acpf = _import("acpf_newton", ACPF_PROJECT / "acpf.py")
feeder = _import("feeder_screen", FEEDER_PROJECT / "feeder.py")


def load_inputs(path: str | Path = HERE / "data" / "screen_inputs.json") -> dict:
    with Path(path).open(encoding="utf-8") as fh:
        return json.load(fh)


def base_current_ka(v_base_kv: float, s_base_mva: float = 1.0) -> float:
    if not (isfinite(v_base_kv) and v_base_kv > 0 and isfinite(s_base_mva) and s_base_mva > 0):
        raise ValueError("Voltage and power bases must be finite and positive.")
    return s_base_mva / (sqrt(3) * v_base_kv)


def peak_load_kw(feeder_dir: Path = FEEDER_DATA) -> float:
    buses, _ = feeder.read_inputs(Path(feeder_dir))
    return sum(b.load_p_kw for b in buses.values())


# ---------------------------------------------------------------------------
# Shared AC case construction
# ---------------------------------------------------------------------------

def source_impedance_pu(fault_current_ka: float, x_over_r: float, v_base_kv: float,
                        s_base_mva: float = 1.0, emf_pu: float = 1.0) -> complex:
    """Thevenin source impedance behind the substation bus from its available
    three-phase fault current: |Z_s| = E / I_sc(pu), split by X/R."""
    if not (isfinite(fault_current_ka) and fault_current_ka > 0 and isfinite(x_over_r) and x_over_r >= 0):
        raise ValueError("Fault current must be positive and X/R nonnegative.")
    i_sc_pu = fault_current_ka / base_current_ka(v_base_kv, s_base_mva)
    mag = emf_pu / i_sc_pu
    r = mag / sqrt(1 + x_over_r ** 2)
    return complex(r, r * x_over_r)


def build_case(
    der_bus: int,
    der_kw: float,
    der_kvar: float = 0.0,
    load_scale: float = 1.0,
    v_base_kv: float = 12.47,
    s_base_mva: float = 1.0,
    z_source: complex | None = None,
    emf_pu: float = 1.0,
    feeder_dir: Path = FEEDER_DATA,
):
    """AC case for the synthetic feeder with loads scaled by ``load_scale``.

    With ``z_source`` the slack becomes an ideal EMF at a new bus 0 behind the
    source impedance, so the substation bus voltage can move. That is the
    right model for an event faster than the substation regulator (RVC).
    """
    if not (isfinite(load_scale) and load_scale >= 0):
        raise ValueError("Load scale must be finite and nonnegative.")
    if not isfinite(der_kvar):
        raise ValueError("DER reactive power must be finite.")
    buses, branches = acpf.feeder_case(feeder_dir, der_bus, 0.0, v_base_kv=v_base_kv,
                                       s_base_mva=s_base_mva, source_v_pu=emf_pu)
    if not isfinite(der_kw) or der_kw < 0:
        raise ValueError("DER output must be finite and nonnegative.")
    p_der = der_kw / 1000 / s_base_mva
    q_der = der_kvar / 1000 / s_base_mva
    out = []
    for b in buses:
        b = replace(b, p_load=b.p_load * load_scale, q_load=b.q_load * load_scale)
        if b.bus_id == der_bus:
            b = replace(b, p_gen=p_der, q_load=b.q_load - q_der)
        out.append(b)
    if z_source is not None:
        out = [replace(b, kind="pq") if b.kind == "slack" else b for b in out]
        out.insert(0, acpf.Bus(0, "slack", 0.0, 0.0, 0.0, emf_pu))
        branches = [acpf.Branch(0, 1, z_source.real, z_source.imag, 0.0, None)] + list(branches)
    return out, branches


def solve_snapshot(buses, branches, v_min=0.95, v_max=1.05, s_base_mva=1.0) -> dict:
    res = acpf.newton_raphson(buses, branches)
    if not res["converged"]:
        return {"converged": False}
    flows = acpf.branch_flows(res, buses, branches)
    vm = dict(zip(res["bus_ids"], res["vm"]))
    feeder_vm = {k: v for k, v in vm.items() if k != 0}
    head = next(f for f in flows if f["from_bus"] == 1 and f["to_bus"] != 0)
    return {
        "converged": True,
        "iterations": res["iterations"],
        "vm": vm,
        "max_v": max(feeder_vm.values()),
        "min_v": min(feeder_vm.values()),
        "voltage_ok": all(v_min - 1e-12 <= v <= v_max + 1e-12 for v in feeder_vm.values()),
        "thermal_ok": not any(f["overloaded"] for f in flows),
        "substation_p_kw": head["p_from"] * s_base_mva * 1000,
        "losses_kw": res["losses"].real * s_base_mva * 1000,
        "flows": flows,
    }


# ---------------------------------------------------------------------------
# Screen 1: short-circuit contribution
# ---------------------------------------------------------------------------

def feeder_impedances(v_base_kv: float, s_base_mva: float = 1.0, feeder_dir: Path = FEEDER_DATA):
    """Bus ids and per-unit series impedances keyed by (from, to)."""
    _, branches = acpf.feeder_case(feeder_dir, 1, 0.0, v_base_kv=v_base_kv, s_base_mva=s_base_mva)
    bus_ids = sorted({b for br in branches for b in (br.from_bus, br.to_bus)})
    return bus_ids, {(br.from_bus, br.to_bus): complex(br.r, br.x) for br in branches}


def fault_study(
    v_base_kv: float,
    inputs: dict,
    der_kva: float = 0.0,
    technology: str = "inverter",
    der_bus: int | None = None,
    fault_multiple: float | None = None,
    feeder_dir: Path = FEEDER_DATA,
) -> dict:
    """Bolted three-phase fault at every feeder bus, with and without DER.

    Network: bus impedance matrix Z = Y^-1 where Y holds the feeder lines, the
    source admittance 1/Z_s at bus 1, and, for synchronous DER, 1/(j X''_d)
    at the DER bus (X''_d converted from machine base to system base).

    Superposition with a fault at bus k (V_k = 0 afterwards):
        V = V0 + Z I_inj - Z[:, k] I_f,   I_f = (V0 + (Z I_inj)_k) / Z_kk
    I_inj is the inverter's current-source injection (zero for synchronous
    DER and for no DER). The inverter current has magnitude m * I_rated and,
    conservatively, the angle that makes its contribution add in phase with
    the grid's at the fault.
    """
    if technology not in ("inverter", "synchronous"):
        raise ValueError("technology must be 'inverter' or 'synchronous'.")
    if not (isfinite(der_kva) and der_kva >= 0):
        raise ValueError("DER rating must be finite and nonnegative.")
    s_base = inputs.get("s_base_mva", 1.0)
    src = inputs["source"]
    d = inputs["der"]
    der_bus = d["bus"] if der_bus is None else der_bus
    m = d["inverter_fault_multiple"] if fault_multiple is None else fault_multiple
    if not (isfinite(m) and m > 0):
        raise ValueError("Inverter fault multiple must be positive.")
    emf = src.get("emf_pu", 1.0)
    i_base = base_current_ka(v_base_kv, s_base)
    zs = source_impedance_pu(src["fault_current_ka"], src["x_over_r"], v_base_kv, s_base, emf)
    bus_ids, zline = feeder_impedances(v_base_kv, s_base, feeder_dir)
    if der_bus not in bus_ids:
        raise ValueError(f"DER bus {der_bus} is not in the feeder.")
    idx = {b: i for i, b in enumerate(bus_ids)}
    n = len(bus_ids)
    s_der = der_kva / 1000 / s_base  # pu on system base

    def zbus(with_machine: bool) -> np.ndarray:
        y = np.zeros((n, n), dtype=complex)
        for (f, t), z in zline.items():
            i, j = idx[f], idx[t]
            y[i, i] += 1 / z
            y[j, j] += 1 / z
            y[i, j] -= 1 / z
            y[j, i] -= 1 / z
        y[idx[1], idx[1]] += 1 / zs
        if with_machine and s_der > 0:
            xdpp_sys = d["synchronous_xdpp_pu"] / s_der
            y[idx[der_bus], idx[der_bus]] += 1 / complex(0, xdpp_sys)
        return np.linalg.inv(y)

    def solve(with_der: bool) -> dict:
        sync = with_der and technology == "synchronous"
        z = zbus(sync)
        v0 = np.full(n, emf, dtype=complex)
        out = {}
        for k in bus_ids:
            kk = idx[k]
            i_inj = np.zeros(n, dtype=complex)
            if with_der and technology == "inverter" and s_der > 0:
                # Worst case: inverter current aligned so Z_kd * I adds to V0.
                angle = -np.angle(z[kk, idx[der_bus]])
                i_inj[idx[der_bus]] = m * s_der * np.exp(1j * angle)
            i_f = (v0[kk] + (z @ i_inj)[kk]) / z[kk, kk]
            v = v0 + z @ i_inj - z[:, kk] * i_f
            branch_ka = {fb: (v[idx[fb[0]]] - v[idx[fb[1]]]) / zl * i_base for fb, zl in zline.items()}
            source_ka = (emf - v[idx[1]]) / zs * i_base
            if with_der and s_der > 0:
                if technology == "inverter":
                    der_ka = i_inj[idx[der_bus]] * i_base
                else:
                    der_ka = (emf - v[idx[der_bus]]) / complex(0, d["synchronous_xdpp_pu"] / s_der) * i_base
            else:
                der_ka = 0j
            out[k] = {"fault_ka": abs(i_f) * i_base, "branch_ka": branch_ka,
                      "source_ka": source_ka, "der_ka": der_ka}
        return out

    base = solve(False)
    withd = solve(True)
    buses = []
    for k in bus_ids:
        b0, b1 = base[k]["fault_ka"], withd[k]["fault_ka"]
        buses.append({"bus": k, "fault_ka_no_der": b0, "fault_ka_with_der": b1,
                      "change_pct": 100 * (b1 - b0) / b0,
                      "der_terminal_ka": abs(withd[k]["der_ka"])})
    devices = []
    for dev in inputs["protective_devices"]:
        key = (dev["from_bus"], dev["to_bus"])
        downstream = _downstream(key[1], zline)
        # Current through the device for each fault it must clear (downstream).
        change = {k: 100 * (abs(withd[k]["branch_ka"][key]) - abs(base[k]["branch_ka"][key]))
                  / abs(base[k]["branch_ka"][key]) for k in downstream}
        duty1 = max(abs(withd[k]["branch_ka"][key]) for k in bus_ids)
        # Without DER a radial device carries no fault current for faults that
        # are not downstream of it, so any current there is DER back-feed
        # flowing toward the source (a sympathetic-trip risk).
        others = [k for k in bus_ids if k not in downstream]
        reverse = max((abs(withd[k]["branch_ka"][key]) for k in others), default=0.0)
        devices.append({
            "name": dev["name"], "kind": dev["kind"], "branch": key,
            "change_pct_by_fault": change,
            "min_change_pct": min(change.values()), "max_change_pct": max(change.values()),
            "max_duty_ka_with_der": duty1, "interrupting_ka": dev["interrupting_ka"],
            "duty_ok": duty1 <= dev["interrupting_ka"],
            "reverse_ka": reverse,
        })
    pcc = next(r for r in buses if r["bus"] == der_bus)
    frac = inputs["thresholds"]["fault_contribution_fraction"]
    ratio = pcc["der_terminal_ka"] / pcc["fault_ka_no_der"]
    return {
        "technology": technology, "der_kva": der_kva, "der_bus": der_bus,
        "v_base_kv": v_base_kv, "i_rated_ka": s_der * i_base, "z_source_pu": zs,
        "buses": buses, "devices": devices,
        "pcc_contribution_ratio": ratio, "threshold": frac,
        "passes_fault_screen": ratio <= frac + 1e-12,
    }


def _downstream(bus: int, zline: dict) -> list[int]:
    children: dict[int, list[int]] = {}
    for f, t in zline:
        children.setdefault(f, []).append(t)
    out, stack = [], [bus]
    while stack:
        b = stack.pop()
        out.append(b)
        stack.extend(children.get(b, []))
    return out


def max_kva_passing_fault_screen(v_base_kv: float, inputs: dict, technology: str = "inverter",
                                 fault_multiple: float | None = None) -> float:
    """Largest DER rating whose contribution at its own PCC stays within the
    threshold fraction of the no-DER fault current there. For a fault at the
    PCC the DER's own current is m * I_rated (inverter) or E / X''_d * I_rated
    (synchronous), both linear in rating, so the limit is closed form."""
    d = inputs["der"]
    frac = inputs["thresholds"]["fault_contribution_fraction"]
    one = fault_study(v_base_kv, inputs, der_kva=0.0)
    i_f = next(r for r in one["buses"] if r["bus"] == d["bus"])["fault_ka_no_der"]
    i_rated_per_kva = base_current_ka(v_base_kv, inputs.get("s_base_mva", 1.0)) / (1000 * inputs.get("s_base_mva", 1.0))
    if technology == "inverter":
        per_kva = (d["inverter_fault_multiple"] if fault_multiple is None else fault_multiple) * i_rated_per_kva
    else:
        per_kva = inputs["source"].get("emf_pu", 1.0) / d["synchronous_xdpp_pu"] * i_rated_per_kva
    return frac * i_f / per_kva


# ---------------------------------------------------------------------------
# Screen 4 (used by 2 and 3): volt-var curve and fixed-point solution
# ---------------------------------------------------------------------------

def volt_var_q(v_pu: float, curve: dict, s_rated_kva: float) -> float:
    """Piecewise-linear volt-var curve, kvar (positive injects). Flat beyond
    the end points, as the curve's end points are the reactive limits."""
    vs = np.asarray(curve["v_pu"], dtype=float) - 1.0 + curve.get("v_ref_pu", 1.0)
    qs = np.asarray(curve["q_fraction_of_kva"], dtype=float)
    if np.any(np.diff(vs) <= 0):
        raise ValueError("Volt-var voltage points must be strictly increasing.")
    if not isfinite(v_pu):
        raise ValueError("Voltage must be finite.")
    return float(np.interp(v_pu, vs, qs)) * s_rated_kva


def fixed_point(update: Callable[[float], float], q0: float = 0.0, damping: float = 0.5,
                tol: float = 1e-6, max_iterations: int = 200) -> dict:
    """Damped fixed-point iteration q <- q + a (g(q) - q). With a = 1 this is
    plain substitution, which converges only if |g'(q*)| < 1; damping with
    0 < a < 1 converges whenever the loop gain |g'| < 2/a - 1."""
    if not (0 < damping <= 1):
        raise ValueError("Damping must be in (0, 1].")
    q = q0
    history = []
    for it in range(1, max_iterations + 1):
        residual = update(q) - q
        history.append(abs(residual))
        if abs(residual) < tol:
            return {"q": q, "converged": True, "iterations": it, "history": history}
        q += damping * residual
        if not isfinite(q):
            break
    return {"q": q, "converged": False, "iterations": max_iterations, "history": history}


def _ac(der_kw: float, q_kvar: float, v_base_kv: float, inputs: dict, load_scale: float,
        der_bus: int, z_source: complex | None) -> dict:
    """One Newton solve with the DER's P and Q fixed (Q > 0 injects)."""
    th = inputs["thresholds"]
    s_base = inputs.get("s_base_mva", 1.0)
    b, br = build_case(der_bus, der_kw, q_kvar, load_scale, v_base_kv, s_base, z_source,
                       inputs["source"].get("emf_pu", 1.0))
    return solve_snapshot(b, br, th["v_min_pu"], th["v_max_pu"], s_base)


def snapshot(der_kw: float, v_base_kv: float, inputs: dict, mode: str = "unity",
             load_scale: float = 1.0, der_bus: int | None = None,
             z_source: complex | None = None, damping: float = 0.5) -> dict:
    """AC snapshot with the DER at unity power factor or on volt-var. Volt-var
    is solved as an outer fixed point around the Newton power flow, using the
    DER bus voltage as the curve input."""
    d = inputs["der"]
    der_bus = d["bus"] if der_bus is None else der_bus

    def run(q_kvar: float) -> dict:
        return _ac(der_kw, q_kvar, v_base_kv, inputs, load_scale, der_bus, z_source)

    if mode == "unity" or der_kw == 0:
        r = run(0.0)
        r.update(der_kvar=0.0, outer_iterations=0)
        return r
    if mode != "volt_var":
        raise ValueError("mode must be 'unity' or 'volt_var'.")
    s_rated = d["inverter_kva_per_kw"] * der_kw
    curve = inputs["volt_var_category_b"]

    def g(q: float) -> float:
        r = run(q)
        if not r["converged"]:
            raise RuntimeError("AC power flow did not converge inside volt-var iteration.")
        q_cmd = volt_var_q(r["vm"][der_bus], curve, s_rated)
        # Apparent-power limit: P is never curtailed in this lab.
        q_cap = sqrt(max(s_rated ** 2 - der_kw ** 2, 0.0))
        return float(np.clip(q_cmd, -q_cap, q_cap))

    fp = fixed_point(g, damping=damping, tol=1e-6 * max(s_rated, 1.0))
    r = run(fp["q"])
    if not fp["converged"]:
        raise RuntimeError("Volt-var fixed point did not converge; lower the damping factor.")
    r.update(der_kvar=fp["q"], outer_iterations=fp["iterations"], outer_converged=fp["converged"],
             outer_history=fp["history"])
    return r


def volt_var_loop_gain(der_kw: float, v_base_kv: float, inputs: dict, load_scale: float = 1.0,
                       damping: float = 0.5, dq_kvar: float = 1.0) -> dict:
    """Loop gain of the volt-var fixed point at its solution, by finite
    differences on the AC model.

    g(q) = Q_curve(V(q)), so g'(q*) = (dQ_curve/dV)(dV/dq) = -k with k >= 0
    (absorbing more lowers V, and the curve then asks for less absorption).
    The damped update q <- q + a (g(q) - q) has local rate |1 - a (1 + k)|,
    which is below 1 exactly when k < 2/a - 1. In the deadband, or with the
    apparent-power clip active, the curve slope is zero and so is k.
    """
    d = inputs["der"]
    der_bus = d["bus"]
    sol = snapshot(der_kw, v_base_kv, inputs, "volt_var", load_scale, damping=damping)
    q = sol["der_kvar"]
    up = _ac(der_kw, q + dq_kvar, v_base_kv, inputs, load_scale, der_bus, None)
    dn = _ac(der_kw, q - dq_kvar, v_base_kv, inputs, load_scale, der_bus, None)
    dv_dq = (up["vm"][der_bus] - dn["vm"][der_bus]) / (2 * dq_kvar)  # pu per kvar
    s_rated = d["inverter_kva_per_kw"] * der_kw
    q_cap = sqrt(max(s_rated ** 2 - der_kw ** 2, 0.0))
    v = sol["vm"][der_bus]
    h = 1e-6
    curve = inputs["volt_var_category_b"]
    slope = (volt_var_q(v + h, curve, s_rated) - volt_var_q(v - h, curve, s_rated)) / (2 * h)
    if abs(q) >= q_cap - 1e-9:
        slope = 0.0
    k = float(-slope * dv_dq) + 0.0  # + 0.0 turns -0.0 into 0.0 in the deadband
    return {"der_kvar": q, "v_pcc": v, "dv_dq_pu_per_kvar": dv_dq,
            "curve_slope_kvar_per_pu": slope, "loop_gain": k,
            "predicted_rate": abs(1 - damping * (1 + k)),
            "history": sol.get("outer_history", [])}


# ---------------------------------------------------------------------------
# Screen 2: rapid voltage change
# ---------------------------------------------------------------------------

def rapid_voltage_change(der_kw: float, v_base_kv: float, inputs: dict, mode: str = "unity",
                         load_scale: float = 1.0, der_bus: int | None = None) -> dict:
    """Voltage step at the PCC for sudden loss of the DER's full P and Q.

    Before: AC solution with the DER (volt-var solved if selected). After:
    the same loads with the DER at zero, the source EMF unchanged and the
    source impedance included, i.e. before any regulator or capacitor acts.
    RVC% = 100 |V_before - V_after| / V_nominal at the PCC.
    """
    src = inputs["source"]
    s_base = inputs.get("s_base_mva", 1.0)
    der_bus = inputs["der"]["bus"] if der_bus is None else der_bus
    zs = source_impedance_pu(src["fault_current_ka"], src["x_over_r"], v_base_kv, s_base,
                             src.get("emf_pu", 1.0))
    before = snapshot(der_kw, v_base_kv, inputs, mode, load_scale, der_bus, z_source=zs)
    after = snapshot(0.0, v_base_kv, inputs, "unity", load_scale, der_bus, z_source=zs)
    if not (before["converged"] and after["converged"]):
        return {"converged": False}
    steps = {b: 100 * abs(before["vm"][b] - after["vm"][b]) for b in before["vm"] if b != 0}
    th = inputs["thresholds"]
    pcc = steps[der_bus]
    return {
        "converged": True, "der_kw": der_kw, "der_kvar": before["der_kvar"],
        "v_before": before["vm"][der_bus], "v_after": after["vm"][der_bus],
        "rvc_pct": pcc, "max_rvc_pct": max(steps.values()),
        "passes": pcc <= th["rvc_limit_pct"] + 1e-12,
        "passes_alternate": pcc <= th["rvc_limit_pct_alternate"] + 1e-12,
    }


# ---------------------------------------------------------------------------
# Screen 3: penetration screens and reverse power flow
# ---------------------------------------------------------------------------

def penetration_screens(der_kw: float, peak_kw: float, minimum_kw: float,
                        peak_fraction: float = 0.15, minimum_fraction: float = 1.0) -> dict:
    """Aggregate DER against a fraction of line-section peak load and of
    minimum load. Both are size proxies for 'will this DER export?'."""
    vals = (der_kw, peak_kw, minimum_kw, peak_fraction, minimum_fraction)
    if any(not isfinite(v) or v < 0 for v in vals) or peak_kw <= 0 or minimum_kw > peak_kw:
        raise ValueError("Need finite nonnegative inputs with 0 < peak and minimum <= peak.")
    return {
        "peak_limit_kw": peak_fraction * peak_kw,
        "minimum_limit_kw": minimum_fraction * minimum_kw,
        "passes_peak_screen": der_kw <= peak_fraction * peak_kw + 1e-9,
        "passes_minimum_screen": der_kw <= minimum_fraction * minimum_kw + 1e-9,
    }


def reverse_flow_onset_kw(v_base_kv: float, inputs: dict, load_scale: float,
                          mode: str = "unity", tol_kw: float = 0.01) -> float:
    """Smallest DER output (kW) at which real power at the substation head
    (branch 1-2, from end) reaches zero, found by bisection on the AC model."""
    def p_head(kw: float) -> float:
        return snapshot(kw, v_base_kv, inputs, mode, load_scale)["substation_p_kw"]
    lo, hi = 0.0, max(50.0, 2 * peak_load_kw() * max(load_scale, 0.05))
    if p_head(lo) <= 0:
        return 0.0
    while p_head(hi) > 0:
        hi *= 2
    while hi - lo > tol_kw:
        mid = 0.5 * (lo + hi)
        if p_head(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


# ---------------------------------------------------------------------------
# Hosting capacity by criterion
# ---------------------------------------------------------------------------

def hosting_capacity(v_base_kv: float, inputs: dict, mode: str = "unity", load_scale: float = 1.0,
                     step_kw: float = 10.0, max_kw: float = 3000.0) -> dict:
    """Largest DER level (on a ``step_kw`` grid) before the first violation of
    each criterion: steady-state voltage, thermal, RVC at the stated limit,
    and RVC at the alternate limit."""
    if not (isfinite(step_kw) and step_kw > 0 and isfinite(max_kw) and max_kw > 0):
        raise ValueError("Step and maximum must be finite and positive.")
    first = {"voltage": None, "thermal": None, "rvc": None, "rvc_alt": None}
    last_ok = dict.fromkeys(first, 0.0)
    kw = 0.0
    while kw <= max_kw + 1e-9 and any(v is None for v in first.values()):
        s = snapshot(kw, v_base_kv, inputs, mode, load_scale)
        r = rapid_voltage_change(kw, v_base_kv, inputs, mode, load_scale)
        checks = {"voltage": s["voltage_ok"], "thermal": s["thermal_ok"],
                  "rvc": r["passes"], "rvc_alt": r["passes_alternate"]}
        for k, ok in checks.items():
            if first[k] is None:
                if ok:
                    last_ok[k] = kw
                else:
                    first[k] = kw
        kw += step_kw
    hc = {k: (last_ok[k] if first[k] is not None else None) for k in first}
    steady = [v for k, v in hc.items() if k in ("voltage", "thermal") and v is not None]
    hc["steady_state"] = min(steady) if steady else None
    return hc
