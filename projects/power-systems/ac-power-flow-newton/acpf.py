"""Balanced positive-sequence AC power flow by full Newton-Raphson, with a
Gauss-Seidel cross-check, plus a matched comparison against the repository's
first-order radial voltage-drop screen.

Conventions
-----------
* Per unit on a single system MVA base. Angles in radians internally.
* Bus types: ``slack`` (|V| and angle fixed), ``pv`` (P and |V| fixed),
  ``pq`` (P and Q fixed).
* Injections are generation minus load: positive P means power leaves the bus
  into the network.
* Branches are pi-equivalent lines: series impedance r + jx and total line
  charging b split equally between the two ends. No off-nominal taps.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from math import isfinite
from pathlib import Path

import numpy as np

BUS_TYPES = ("slack", "pv", "pq")


@dataclass(frozen=True)
class Bus:
    bus_id: int
    kind: str
    p_load: float  # pu
    q_load: float  # pu
    p_gen: float  # pu
    v_set: float  # pu, slack and pv only


@dataclass(frozen=True)
class Branch:
    from_bus: int
    to_bus: int
    r: float
    x: float
    b: float = 0.0
    rating: float | None = None  # pu MVA


def load_case(data_dir: str | Path, base_mva: float = 100.0) -> tuple[list[Bus], list[Branch]]:
    """Read ``buses.csv`` (MW, Mvar) and ``branches.csv`` (pu) into per-unit objects."""
    data_dir = Path(data_dir)
    buses = []
    with (data_dir / "buses.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            buses.append(Bus(
                bus_id=int(row["bus_id"]),
                kind=row["type"].strip().lower(),
                p_load=float(row["p_load_mw"]) / base_mva,
                q_load=float(row["q_load_mvar"]) / base_mva,
                p_gen=float(row["p_gen_mw"] or 0) / base_mva,
                v_set=float(row["v_set_pu"]) if row["v_set_pu"] else 1.0,
            ))
    branches = []
    with (data_dir / "branches.csv").open(newline="", encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            rating = row.get("rating_mva")
            branches.append(Branch(
                int(row["from_bus"]), int(row["to_bus"]), float(row["r_pu"]),
                float(row["x_pu"]), float(row.get("b_shunt_pu") or 0),
                float(rating) / base_mva if rating else None,
            ))
    return buses, branches


def validate(buses: list[Bus], branches: list[Branch]) -> None:
    ids = [b.bus_id for b in buses]
    if len(ids) < 2 or len(set(ids)) != len(ids):
        raise ValueError("Need at least two buses with unique ids.")
    kinds = [b.kind for b in buses]
    if any(k not in BUS_TYPES for k in kinds):
        raise ValueError(f"Bus type must be one of {BUS_TYPES}.")
    if kinds.count("slack") != 1:
        raise ValueError("Exactly one slack bus is required.")
    for b in buses:
        if not all(isfinite(v) for v in (b.p_load, b.q_load, b.p_gen, b.v_set)):
            raise ValueError(f"Bus {b.bus_id} has a non-finite value.")
        if b.v_set <= 0:
            raise ValueError(f"Bus {b.bus_id} voltage setpoint must be positive.")
    known = set(ids)
    seen = set()
    for br in branches:
        if br.from_bus not in known or br.to_bus not in known or br.from_bus == br.to_bus:
            raise ValueError(f"Branch {br.from_bus}-{br.to_bus} references an unknown bus or is a self-loop.")
        if br.r < 0 or (br.r == 0 and br.x == 0):
            raise ValueError(f"Branch {br.from_bus}-{br.to_bus} needs nonnegative r and nonzero impedance.")
        key = frozenset((br.from_bus, br.to_bus))
        if key in seen:
            raise ValueError(f"Duplicate branch {br.from_bus}-{br.to_bus}; combine parallel circuits first.")
        seen.add(key)
    # connectivity
    adj = {i: set() for i in ids}
    for br in branches:
        adj[br.from_bus].add(br.to_bus)
        adj[br.to_bus].add(br.from_bus)
    stack, reached = [ids[0]], set()
    while stack:
        n = stack.pop()
        if n in reached:
            continue
        reached.add(n)
        stack.extend(adj[n] - reached)
    if reached != known:
        raise ValueError("Network is not connected.")


def build_ybus(buses: list[Bus], branches: list[Branch]) -> np.ndarray:
    idx = {b.bus_id: i for i, b in enumerate(buses)}
    y = np.zeros((len(buses), len(buses)), dtype=complex)
    for br in branches:
        i, j = idx[br.from_bus], idx[br.to_bus]
        ys = 1.0 / complex(br.r, br.x)
        ysh = 0.5j * br.b
        y[i, i] += ys + ysh
        y[j, j] += ys + ysh
        y[i, j] -= ys
        y[j, i] -= ys
    return y


def _injections(v: np.ndarray, ybus: np.ndarray) -> np.ndarray:
    return v * np.conj(ybus @ v)


def newton_raphson(
    buses: list[Bus],
    branches: list[Branch],
    tolerance: float = 1e-10,
    max_iterations: int = 30,
) -> dict:
    """Polar-form full Newton-Raphson. Returns voltages, injections and the
    max-mismatch history so convergence order can be inspected."""
    validate(buses, branches)
    if not (isfinite(tolerance) and tolerance > 0):
        raise ValueError("Tolerance must be finite and positive.")
    ybus = build_ybus(buses, branches)
    n = len(buses)
    p_spec = np.array([b.p_gen - b.p_load for b in buses])
    q_spec = np.array([-b.q_load for b in buses])
    vm = np.array([b.v_set if b.kind in ("slack", "pv") else 1.0 for b in buses])
    va = np.zeros(n)
    pv_pq = [i for i, b in enumerate(buses) if b.kind != "slack"]
    pq = [i for i, b in enumerate(buses) if b.kind == "pq"]
    history = []
    converged = False
    for iteration in range(max_iterations + 1):
        v = vm * np.exp(1j * va)
        s = _injections(v, ybus)
        dp = p_spec[pv_pq] - s.real[pv_pq]
        dq = q_spec[pq] - s.imag[pq]
        mismatch = np.concatenate([dp, dq])
        worst = float(np.max(np.abs(mismatch))) if mismatch.size else 0.0
        history.append(worst)
        if worst < tolerance:
            converged = True
            break
        if iteration == max_iterations:
            break
        # Analytic Jacobian (polar form).
        diag_v = np.diag(v)
        diag_i = np.diag(ybus @ v)
        diag_vnorm = np.diag(v / np.abs(v))
        ds_dva = 1j * diag_v @ np.conj(diag_i - ybus @ diag_v)
        ds_dvm = diag_v @ np.conj(ybus @ diag_vnorm) + np.conj(diag_i) @ diag_vnorm
        j11 = ds_dva.real[np.ix_(pv_pq, pv_pq)]
        j12 = ds_dvm.real[np.ix_(pv_pq, pq)]
        j21 = ds_dva.imag[np.ix_(pq, pv_pq)]
        j22 = ds_dvm.imag[np.ix_(pq, pq)]
        jac = np.block([[j11, j12], [j21, j22]])
        try:
            dx = np.linalg.solve(jac, mismatch)
        except np.linalg.LinAlgError:
            break
        va[pv_pq] += dx[: len(pv_pq)]
        vm[pq] += dx[len(pv_pq):]
    v = vm * np.exp(1j * va)
    s = _injections(v, ybus)
    return {
        "converged": converged,
        "iterations": len(history) - 1,
        "mismatch_history": history,
        "v": v,
        "vm": np.abs(v),
        "va_deg": np.degrees(np.angle(v)),
        "s_injection": s,
        "losses": complex(np.sum(s)),
        "bus_ids": [b.bus_id for b in buses],
        "ybus": ybus,
    }


def gauss_seidel(
    buses: list[Bus],
    branches: list[Branch],
    tolerance: float = 1e-10,
    max_iterations: int = 20000,
) -> dict:
    """Independent cross-check. Slow (linear convergence) but shares no code
    with the Newton solver beyond the admittance matrix."""
    validate(buses, branches)
    ybus = build_ybus(buses, branches)
    n = len(buses)
    p_spec = np.array([b.p_gen - b.p_load for b in buses])
    q_spec = np.array([-b.q_load for b in buses])
    v = np.array([b.v_set if b.kind in ("slack", "pv") else 1.0 for b in buses], dtype=complex)
    for iteration in range(1, max_iterations + 1):
        biggest = 0.0
        for i, b in enumerate(buses):
            if b.kind == "slack":
                continue
            q_i = q_spec[i]
            if b.kind == "pv":
                q_i = float(np.imag(v[i] * np.conj(ybus[i] @ v)))
            sigma = ybus[i] @ v - ybus[i, i] * v[i]
            new = (complex(p_spec[i], -q_i) / np.conj(v[i]) - sigma) / ybus[i, i]
            if b.kind == "pv":
                new = b.v_set * new / abs(new)
            biggest = max(biggest, abs(new - v[i]))
            v[i] = new
        if biggest < tolerance:
            return {"converged": True, "iterations": iteration, "v": v}
    return {"converged": False, "iterations": max_iterations, "v": v}


def branch_flows(result: dict, buses: list[Bus], branches: list[Branch]) -> list[dict]:
    idx = {b.bus_id: i for i, b in enumerate(buses)}
    v = result["v"]
    rows = []
    for br in branches:
        i, j = idx[br.from_bus], idx[br.to_bus]
        ys = 1.0 / complex(br.r, br.x)
        ysh = 0.5j * br.b
        i_ij = (v[i] - v[j]) * ys + v[i] * ysh
        i_ji = (v[j] - v[i]) * ys + v[j] * ysh
        s_ij = v[i] * np.conj(i_ij)
        s_ji = v[j] * np.conj(i_ji)
        loading = max(abs(s_ij), abs(s_ji))
        rows.append({
            "from_bus": br.from_bus,
            "to_bus": br.to_bus,
            "p_from": s_ij.real,
            "q_from": s_ij.imag,
            "p_to": s_ji.real,
            "q_to": s_ji.imag,
            "loss_p": (s_ij + s_ji).real,
            "s_max": loading,
            "rating": br.rating,
            "overloaded": br.rating is not None and loading > br.rating + 1e-12,
        })
    return rows


def dc_angles_deg(buses: list[Bus], branches: list[Branch]) -> np.ndarray:
    """Lossless DC approximation on the same case, for comparison."""
    idx = {b.bus_id: i for i, b in enumerate(buses)}
    n = len(buses)
    bmat = np.zeros((n, n))
    for br in branches:
        i, j = idx[br.from_bus], idx[br.to_bus]
        bmat[i, i] += 1 / br.x
        bmat[j, j] += 1 / br.x
        bmat[i, j] -= 1 / br.x
        bmat[j, i] -= 1 / br.x
    slack = next(i for i, b in enumerate(buses) if b.kind == "slack")
    keep = [i for i in range(n) if i != slack]
    p = np.array([b.p_gen - b.p_load for b in buses])
    theta = np.zeros(n)
    theta[keep] = np.linalg.solve(bmat[np.ix_(keep, keep)], p[keep])
    return np.degrees(theta)


# ---------------------------------------------------------------------------
# Matched comparison with the radial DER screen
# ---------------------------------------------------------------------------

def feeder_case(
    feeder_dir: str | Path,
    der_bus: int,
    der_kw: float,
    v_base_kv: float = 12.47,
    s_base_mva: float = 1.0,
    source_v_pu: float = 1.0,
    der_kvar: float = 0.0,
) -> tuple[list[Bus], list[Branch]]:
    """Convert the radial-der-hosting-capacity synthetic feeder (kW, kvar, ohm,
    MVA) to a per-unit AC case with the substation as slack. ``der_kvar`` is
    reactive injection (negative absorbs), for volt-var style sensitivity."""
    feeder_dir = Path(feeder_dir)
    z_base = v_base_kv ** 2 / s_base_mva
    buses = []
    with (feeder_dir / "buses.csv").open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    ids = [int(r["bus_id"]) for r in rows]
    if der_bus not in ids:
        raise ValueError(f"DER bus {der_bus} is not in the feeder.")
    if not isfinite(der_kw) or der_kw < 0:
        raise ValueError("DER output must be finite and nonnegative.")
    for r in rows:
        bid = int(r["bus_id"])
        p = float(r["load_p_kw"]) / 1000 / s_base_mva
        q = float(r["load_q_kvar"]) / 1000 / s_base_mva
        gen = der_kw / 1000 / s_base_mva if bid == der_bus else 0.0
        qgen = der_kvar / 1000 / s_base_mva if bid == der_bus else 0.0
        kind = "slack" if bid == 1 else "pq"
        buses.append(Bus(bid, kind, p, q - qgen, gen, source_v_pu))
    branches = []
    with (feeder_dir / "lines.csv").open(newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            branches.append(Branch(
                int(r["from_bus"]), int(r["to_bus"]),
                float(r["r_ohm"]) / z_base, float(r["x_ohm"]) / z_base, 0.0,
                float(r["thermal_limit_mva"]) / s_base_mva,
            ))
    return buses, branches


def feeder_ac_snapshot(feeder_dir, der_bus, der_kw, v_min=0.95, v_max=1.05, **kw) -> dict:
    buses, branches = feeder_case(feeder_dir, der_bus, der_kw, **kw)
    res = newton_raphson(buses, branches)
    if not res["converged"]:
        return {"der_kw": der_kw, "converged": False}
    flows = branch_flows(res, buses, branches)
    vm = dict(zip(res["bus_ids"], res["vm"]))
    return {
        "der_kw": der_kw,
        "converged": True,
        "iterations": res["iterations"],
        "vm": vm,
        "max_v": max(vm.values()),
        "min_v": min(vm.values()),
        "losses_kw": res["losses"].real * kw.get("s_base_mva", 1.0) * 1000,
        "voltage_ok": all(v_min - 1e-12 <= v <= v_max + 1e-12 for v in vm.values()),
        "thermal_ok": not any(f["overloaded"] for f in flows),
        "reverse_flow": any(f["p_from"] < 0 for f in flows),
    }
