"""AC feasibility check of a DC-OPF dispatch on the Y2-04 three-bus network.

Standard library only. The network is Problem Set 2's triangle with
series resistance added (r = x / 10) and lagging power-factor loads.
A Newton-Raphson AC power flow (bus 1 slack, bus 2 PV, bus 3 PQ when its
generator is off) re-solves the DC-OPF dispatch and reports what the DC
model left out: losses, apparent-power (MVA) branch loading, voltage
magnitudes, generator reactive output and marginal loss factors. A
one-dimensional redispatch then restores MVA feasibility and prices the
DC model's error. Synthetic teaching data only.
"""
from __future__ import annotations

import argparse
import cmath
import json
import math
from dataclasses import dataclass, field

BASE_MVA = 100.0


@dataclass(frozen=True)
class Branch:
    i: int
    j: int
    r: float  # pu
    x: float  # pu
    limit_mva: float

    @property
    def y(self) -> complex:
        return 1.0 / complex(self.r, self.x)


@dataclass
class Case:
    branches: tuple = (
        Branch(1, 2, 0.010, 0.10, 60.0),
        Branch(1, 3, 0.020, 0.20, 60.0),
        Branch(2, 3, 0.010, 0.10, 60.0),
    )
    load_mw: dict = field(default_factory=lambda: {1: 0.0, 2: 100.0, 3: 100.0})
    power_factor: float = 0.95
    v_set: dict = field(default_factory=lambda: {1: 1.0, 2: 1.0, 3: 1.0})
    costs: dict = field(default_factory=lambda: {1: 20.0, 2: 50.0, 3: 80.0})
    gmax: dict = field(default_factory=lambda: {1: 150.0, 2: 100.0, 3: 100.0})

    def load_mvar(self, bus: int) -> float:
        pf = self.power_factor
        if not 0 < pf <= 1:
            raise ValueError("power_factor must be in (0, 1]")
        return self.load_mw[bus] * math.tan(math.acos(pf))


def ybus(case: Case) -> list[list[complex]]:
    y = [[0j] * 3 for _ in range(3)]
    for b in case.branches:
        i, j = b.i - 1, b.j - 1
        y[i][i] += b.y
        y[j][j] += b.y
        y[i][j] -= b.y
        y[j][i] -= b.y
    return y


def _injections(y, v):
    return [v[k] * (sum(y[k][m] * v[m] for m in range(3))).conjugate() for k in range(3)]


def _solve(a, b):
    """Gaussian elimination with partial pivoting."""
    n = len(b)
    m = [row[:] + [b[k]] for k, row in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(m[r][c]))
        if abs(m[p][c]) < 1e-14:
            raise ValueError("singular Jacobian")
        m[c], m[p] = m[p], m[c]
        for r in range(c + 1, n):
            f = m[r][c] / m[c][c]
            for k in range(c, n + 1):
                m[r][k] -= f * m[c][k]
    x = [0.0] * n
    for r in range(n - 1, -1, -1):
        x[r] = (m[r][n] - sum(m[r][k] * x[k] for k in range(r + 1, n))) / m[r][r]
    return x


def ac_power_flow(case: Case, g2_mw: float, g3_mw: float, tol: float = 1e-10, max_iter: int = 30) -> dict:
    """Newton-Raphson power flow. Bus 1 slack; bus 2 PV; bus 3 PV if g3 > 0, else PQ."""
    y = ybus(case)
    bus3_pv = g3_mw > 0
    p_spec = {2: (g2_mw - case.load_mw[2]) / BASE_MVA, 3: (g3_mw - case.load_mw[3]) / BASE_MVA}
    q_spec3 = -case.load_mvar(3) / BASE_MVA
    th = [0.0, 0.0, 0.0]
    vm = [case.v_set[1], case.v_set[2], case.v_set[3] if bus3_pv else 1.0]

    def mismatch(state):
        t2, t3, v3 = state
        v = [cmath.rect(vm[0], 0.0), cmath.rect(vm[1], t2), cmath.rect(v3, t3)]
        s = _injections(y, v)
        f = [s[1].real - p_spec[2], s[2].real - p_spec[3]]
        if not bus3_pv:
            f.append(s[2].imag - q_spec3)
        return f

    state = [th[1], th[2], vm[2]]
    n = 3 if not bus3_pv else 2
    for it in range(max_iter):
        f = mismatch(state)
        if max(abs(x) for x in f) < tol:
            break
        jac = [[0.0] * n for _ in range(n)]
        h = 1e-7
        for c in range(n):
            s2 = state[:]
            s2[c] += h
            f2 = mismatch(s2)
            for r in range(n):
                jac[r][c] = (f2[r] - f[r]) / h
        dx = _solve(jac, [-v for v in f])
        for c in range(n):
            state[c] += dx[c]
    else:
        raise RuntimeError("power flow did not converge")
    t2, t3, v3 = state
    v = [cmath.rect(vm[0], 0.0), cmath.rect(vm[1], t2), cmath.rect(v3, t3)]
    s = _injections(y, v)
    gen_mw = {1: s[0].real * BASE_MVA + case.load_mw[1], 2: g2_mw, 3: g3_mw}
    gen_mvar = {
        1: s[0].imag * BASE_MVA + case.load_mvar(1),
        2: s[1].imag * BASE_MVA + case.load_mvar(2),
        3: (s[2].imag * BASE_MVA + case.load_mvar(3)) if bus3_pv else 0.0,
    }
    flows = {}
    for b in case.branches:
        vi, vj = v[b.i - 1], v[b.j - 1]
        sij = vi * ((vi - vj) * b.y).conjugate() * BASE_MVA
        sji = vj * ((vj - vi) * b.y).conjugate() * BASE_MVA
        flows[f"{b.i}-{b.j}"] = {
            "p_from_mw": sij.real,
            "q_from_mvar": sij.imag,
            "mva_max_end": max(abs(sij), abs(sji)),
            "loss_mw": (sij + sji).real,
            "limit_mva": b.limit_mva,
        }
    losses = sum(f["loss_mw"] for f in flows.values())
    cost = sum(case.costs[k] * gen_mw[k] for k in (1, 2, 3))
    return {
        "iterations": it,
        "voltage_pu": {1: abs(v[0]), 2: abs(v[1]), 3: abs(v[2])},
        "angle_deg": {1: 0.0, 2: math.degrees(t2), 3: math.degrees(t3)},
        "gen_mw": gen_mw,
        "gen_mvar": gen_mvar,
        "flows": flows,
        "losses_mw": losses,
        "cost_per_hour": cost,
        "max_loading_pct": max(100.0 * f["mva_max_end"] / f["limit_mva"] for f in flows.values()),
    }


def dc_flows(g2_mw: float, g3_mw: float, case: Case) -> dict:
    """Lossless DC flows for the same injections (bus 1 balances)."""
    p2 = (g2_mw - case.load_mw[2]) / BASE_MVA
    p3 = (g3_mw - case.load_mw[3]) / BASE_MVA
    b = {(br.i, br.j): 1.0 / br.x for br in case.branches}
    b12, b13, b23 = b[(1, 2)], b[(1, 3)], b[(2, 3)]
    a = [[b12 + b23, -b23], [-b23, b13 + b23]]
    t2, t3 = _solve(a, [p2, p3])
    return {
        "1-2": BASE_MVA * (0 - t2) * b12,
        "1-3": BASE_MVA * (0 - t3) * b13,
        "2-3": BASE_MVA * (t2 - t3) * b23,
    }


def marginal_loss_factors(case: Case, g2_mw: float, g3_mw: float, h: float = 0.1) -> dict:
    """d(slack output)/d(load at bus k), by finite difference, for k = 2, 3.

    A value above 1 means one more MW of load at bus k needs more than one
    MW from the slack bus: the excess is incremental losses.
    """
    base = ac_power_flow(case, g2_mw, g3_mw)["gen_mw"][1]
    out = {}
    for k in (2, 3):
        c2 = Case(case.branches, dict(case.load_mw), case.power_factor, dict(case.v_set), dict(case.costs), dict(case.gmax))
        c2.load_mw[k] += h
        out[k] = (ac_power_flow(c2, g2_mw, g3_mw)["gen_mw"][1] - base) / h
    return out


def redispatch_for_mva(case: Case, g3_mw: float = 0.0, step: float = 0.001) -> dict:
    """Smallest G2 output (cheapest, since G1 is cheaper) that keeps every branch within its MVA limit."""
    lo, hi = 0.0, case.gmax[2]

    def ok(g2):
        r = ac_power_flow(case, g2, g3_mw)
        return r["max_loading_pct"] <= 100.0 and r["gen_mw"][1] <= case.gmax[1]

    if not ok(hi):
        raise ValueError("no feasible G2 with this G3")
    if ok(lo):
        return {"g2_mw": lo, **ac_power_flow(case, lo, g3_mw)}
    while hi - lo > step:
        mid = 0.5 * (lo + hi)
        if ok(mid):
            hi = mid
        else:
            lo = mid
    return {"g2_mw": hi, **ac_power_flow(case, hi, g3_mw)}


DC_OPF_DISPATCH = {1: 340.0 / 3.0, 2: 260.0 / 3.0, 3: 0.0}  # Problem Set 2 solution: 113.333, 86.667, 0
DC_OPF_COST = 6600.0


def default_case() -> dict:
    case = Case()
    g2, g3 = DC_OPF_DISPATCH[2], DC_OPF_DISPATCH[3]
    ac = ac_power_flow(case, g2, g3)
    dc = dc_flows(g2, g3, case)
    mlf = marginal_loss_factors(case, g2, g3)
    fixed = redispatch_for_mva(case, g3)
    unity = ac_power_flow(Case(power_factor=1.0), g2, g3)
    low_pf = ac_power_flow(Case(power_factor=0.90), g2, g3)
    fixed_unity = redispatch_for_mva(Case(power_factor=1.0), g3)
    return {
        "dc_opf": {"dispatch_mw": DC_OPF_DISPATCH, "cost_per_hour": DC_OPF_COST, "flows_mw": dc},
        "ac_at_dc_dispatch": ac,
        "marginal_loss_factors": mlf,
        "loss_adjusted_marginal_cost_at_bus": {k: case.costs[1] * f for k, f in mlf.items()},
        "mva_feasible_redispatch": fixed,
        "redispatch_cost_increase_per_hour": fixed["cost_per_hour"] - ac["cost_per_hour"],
        "ac_minus_dc_cost_at_dc_dispatch": ac["cost_per_hour"] - DC_OPF_COST,
        "unity_pf_at_dc_dispatch": {"max_loading_pct": unity["max_loading_pct"], "losses_mw": unity["losses_mw"],
                                    "voltage_pu": unity["voltage_pu"]},
        "unity_pf_redispatch_g2_mw": fixed_unity["g2_mw"],
        "dc_equivalent_limit_12_mw": dc_flows(fixed["g2_mw"], g3, case)["1-2"],
        "dc_equivalent_limit_12_mw_unity_pf": dc_flows(fixed_unity["g2_mw"], g3, Case(power_factor=1.0))["1-2"],
        "pf_090_at_dc_dispatch": {"max_loading_pct": low_pf["max_loading_pct"], "losses_mw": low_pf["losses_mw"],
                                  "voltage_pu": low_pf["voltage_pu"], "gen_mvar": low_pf["gen_mvar"]},
    }


def _round(obj, digits: int = 4):
    if isinstance(obj, float):
        return round(obj, digits)
    if isinstance(obj, dict):
        return {str(k): _round(v, digits) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_round(v, digits) for v in obj]
    return obj


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-json")
    args = parser.parse_args()
    text = json.dumps(_round(default_case()), indent=2)
    if args.output_json:
        with open(args.output_json, "w", encoding="utf-8") as fh:
            fh.write(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
