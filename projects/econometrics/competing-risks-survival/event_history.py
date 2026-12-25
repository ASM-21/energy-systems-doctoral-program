"""Generic event-history estimators for interconnection time-to-disposition.

Standard library only. This module extends ``survival.py`` (which fixes the
causes to approval, withdrawal and denial) with estimators that take any set
of cause labels:

* Kaplan-Meier survival with Greenwood standard errors;
* Nelson-Aalen cumulative cause-specific hazards;
* Aalen-Johansen cumulative incidence for arbitrary causes;
* the inverse-probability-of-censoring-weighted (IPCW) subdistribution
  product-limit estimator, which reproduces Aalen-Johansen;
* a one-binary-covariate proportional hazards fit, either cause-specific
  (Cox) or subdistribution (Fine-Gray, IPCW risk set);
* the Aalen-Johansen estimator of state occupation probabilities in a
  Markov multi-state model;
* synthetic data generators with known analytic benchmarks.

Records for competing-risks functions are dicts with ``time`` (positive),
``event`` (a cause label or ``"censored"``) and, for regression, ``x`` (0 or
1). At tied times, events are processed before censoring removals, so a unit
censored at t is in the risk set at t.

All example data are synthetic. Nothing here estimates any utility's
processing outcomes.
"""
from __future__ import annotations

from bisect import bisect_left
from collections import defaultdict
from math import exp, isfinite, sqrt
import random

CENSORED = "censored"


# ---------------------------------------------------------------------------
# Validation and helpers
# ---------------------------------------------------------------------------

def validate(records, causes):
    """Return cleaned records; raise ValueError on malformed input."""
    if not records:
        raise ValueError("At least one record is required")
    causes = tuple(causes)
    if not causes or CENSORED in causes or len(set(causes)) != len(causes):
        raise ValueError("causes must be distinct labels other than 'censored'")
    allowed = set(causes) | {CENSORED}
    cleaned = []
    for index, row in enumerate(records):
        if "time" not in row or "event" not in row:
            raise ValueError(f"Record {index} requires time and event")
        time = row["time"]
        if isinstance(time, bool) or not isinstance(time, (int, float)) \
                or not isfinite(time) or time <= 0:
            raise ValueError(f"Record {index} time must be finite and positive")
        if row["event"] not in allowed:
            raise ValueError(f"Record {index} has unknown event: {row['event']}")
        item = {"time": float(time), "event": row["event"]}
        if "x" in row:
            if row["x"] not in (0, 1):
                raise ValueError(f"Record {index} covariate x must be 0 or 1")
            item["x"] = row["x"]
        cleaned.append(item)
    return cleaned


def _grouped(records, labels):
    groups = defaultdict(lambda: {label: 0 for label in labels})
    for row in records:
        groups[row["time"]][row["event"]] += 1
    return groups


def value_at(curve, time, field, default=None):
    """Right-continuous step value of ``field`` at ``time``."""
    if not isinstance(time, (int, float)) or not isfinite(time) or time < 0:
        raise ValueError("evaluation time must be finite and nonnegative")
    value = default
    for row in curve:
        if row["time"] <= time:
            value = row[field]
        else:
            break
    if value is None:
        raise ValueError("no default given and time precedes the first step")
    return float(value)


# ---------------------------------------------------------------------------
# Kaplan-Meier, Nelson-Aalen, Aalen-Johansen
# ---------------------------------------------------------------------------

def kaplan_meier(records, causes, event_causes=None):
    """Kaplan-Meier survival with Greenwood standard errors.

    ``event_causes`` are the causes treated as the event of interest. Records
    with any other cause are treated as censored, which is the naive
    one-minus-KM approach to a single cause. ``None`` means every cause is an
    event, giving the probability of remaining undisposed.
    """
    cleaned = validate(records, causes)
    event_causes = set(causes if event_causes is None else event_causes)
    if not event_causes <= set(causes):
        raise ValueError("event_causes must be a subset of causes")
    groups = _grouped(cleaned, tuple(causes) + (CENSORED,))
    at_risk = len(cleaned)
    survival = 1.0
    greenwood = 0.0
    output = []
    for time in sorted(groups):
        counts = groups[time]
        events = sum(counts[c] for c in event_causes)
        removed = sum(counts.values())
        if events:
            survival *= 1.0 - events / at_risk
            if at_risk > events:
                greenwood += events / (at_risk * (at_risk - events))
        se = survival * sqrt(greenwood) if survival > 0 else 0.0
        output.append({
            "time": time, "at_risk": at_risk, "events": events,
            "removed_without_event": removed - events,
            "survival": survival, "one_minus_survival": 1.0 - survival,
            "greenwood_se": se,
        })
        at_risk -= removed
    return output


def nelson_aalen(records, causes, cause):
    """Cumulative cause-specific hazard: sum of d_k(t) / n(t)."""
    if cause not in causes:
        raise ValueError("cause must be one of causes")
    cleaned = validate(records, causes)
    groups = _grouped(cleaned, tuple(causes) + (CENSORED,))
    at_risk = len(cleaned)
    cumulative = 0.0
    output = []
    for time in sorted(groups):
        counts = groups[time]
        cumulative += counts[cause] / at_risk
        output.append({"time": time, "at_risk": at_risk,
                       "events": counts[cause], "cumulative_hazard": cumulative})
        at_risk -= sum(counts.values())
    return output


def aalen_johansen(records, causes):
    """Cumulative incidence functions for any set of mutually exclusive causes."""
    cleaned = validate(records, causes)
    causes = tuple(causes)
    groups = _grouped(cleaned, causes + (CENSORED,))
    at_risk = len(cleaned)
    event_free = 1.0
    cif = {c: 0.0 for c in causes}
    output = []
    for time in sorted(groups):
        counts = groups[time]
        total = sum(counts[c] for c in causes)
        for c in causes:
            cif[c] += event_free * counts[c] / at_risk
        event_free *= 1.0 - total / at_risk
        row = {"time": time, "at_risk": at_risk, "event_free": event_free}
        for c in causes:
            row[f"cif_{c}"] = cif[c]
            row[f"d_{c}"] = counts[c]
        row["censored"] = counts[CENSORED]
        output.append(row)
        at_risk -= sum(counts.values())
    return output


def bootstrap_cif(records, causes, cause, horizon, reps=500, seed=1, level=0.95):
    """Percentile bootstrap interval for an Aalen-Johansen CIF at ``horizon``."""
    cleaned = validate(records, causes)
    if not isinstance(reps, int) or reps < 20:
        raise ValueError("reps must be an integer of at least 20")
    rng = random.Random(seed)
    n = len(cleaned)
    draws = []
    for _ in range(reps):
        sample = [cleaned[rng.randrange(n)] for _ in range(n)]
        draws.append(value_at(aalen_johansen(sample, causes), horizon,
                              f"cif_{cause}", default=0.0))
    draws.sort()
    lo = draws[int((1 - level) / 2 * reps)]
    hi = draws[min(reps - 1, int((1 + level) / 2 * reps))]
    return lo, hi


# ---------------------------------------------------------------------------
# Subdistribution (Fine-Gray) risk sets
# ---------------------------------------------------------------------------

def _censoring_survival(records):
    """Kaplan-Meier of the censoring distribution, G(t), as a step function.

    Events at a tied time are treated as occurring before censoring, so a
    unit censored at t counts as "at risk of being censored" at t only after
    the events. Returns a list of (time, G(t)) after each censoring time.
    """
    groups = defaultdict(lambda: [0, 0])  # [events, censored]
    for row in records:
        groups[row["time"]][0 if row["event"] != CENSORED else 1] += 1
    at_risk = len(records)
    g = 1.0
    steps = []
    for time in sorted(groups):
        events, censored = groups[time]
        at_risk_c = at_risk - events
        if censored:
            g *= 1.0 - censored / at_risk_c
            steps.append((time, g))
        at_risk -= events + censored
    return steps


def _g_before(steps, time):
    """G(t-): censoring survival just before ``time``."""
    k = bisect_left([t for t, _ in steps], time)
    return steps[k - 1][1] if k else 1.0


def _risk_sums(cleaned, cause, method, times, group=None):
    """Weighted risk-set size at each time in ``times`` (sorted ascending).

    cause_specific: number with T >= t. subdistribution: that plus
    G(t-) * sum over competing events with T_i < t of 1 / G(T_i-).
    ``group`` restricts the sums to records with x == group.
    """
    rows = [r for r in cleaned if group is None or r["x"] == group]
    all_times = sorted(r["time"] for r in rows)
    steps = _censoring_survival(cleaned) if method == "subdistribution" else []
    step_times = [t for t, _ in steps]
    competing = sorted((r["time"], 1.0 / _g_before(steps, r["time"]))
                       for r in rows if r["event"] not in (cause, CENSORED)) \
        if method == "subdistribution" else []
    comp_times = [t for t, _ in competing]
    prefix = [0.0]
    for _, inv in competing:
        prefix.append(prefix[-1] + inv)
    out = []
    for time in times:
        value = len(all_times) - bisect_left(all_times, time)
        if method == "subdistribution":
            k = bisect_left(step_times, time)
            g = steps[k - 1][1] if k else 1.0
            value += g * prefix[bisect_left(comp_times, time)]
        out.append(value)
    return out


def subdistribution_weights(records, causes, cause):
    """Return (records, w) where w(row, t) is the Fine-Gray IPCW risk-set weight.

    Unit i is in the subdistribution risk set at t with weight 1 if it has
    not yet had any event and is uncensored at t-, and with weight
    G(t-)/G(T_i-) if it had a competing event at T_i < t (it remains "at risk"
    for the cause of interest, but its weight decays as censoring would have
    removed it). Units with the cause of interest or censoring before t are
    out. G is the Kaplan-Meier survival function of the censoring time.
    This is the left-limit form of the weight; some software uses
    G(t)/G(min(t, T_i)) instead, which can differ slightly at tied times.
    """
    cleaned = validate(records, causes)
    if cause not in causes:
        raise ValueError("cause must be one of causes")
    steps = _censoring_survival(cleaned)

    def weight(row, time):
        if row["time"] >= time:
            return 1.0
        if row["event"] in (cause, CENSORED):
            return 0.0
        denom = _g_before(steps, row["time"])
        return _g_before(steps, time) / denom if denom > 0 else 0.0

    return cleaned, weight


def subdistribution_cif(records, causes, cause):
    """Product-limit CIF from the IPCW subdistribution hazard.

    1 - prod(1 - d_k(t) / R_w(t)). With this weighting it reproduces the
    Aalen-Johansen cumulative incidence, which the tests check numerically.
    """
    cleaned = validate(records, causes)
    if cause not in causes:
        raise ValueError("cause must be one of causes")
    counts = defaultdict(int)
    for r in cleaned:
        if r["event"] == cause:
            counts[r["time"]] += 1
    times = sorted(counts)
    risks = _risk_sums(cleaned, cause, "subdistribution", times)
    surv = 1.0
    output = []
    for time, risk in zip(times, risks):
        surv *= 1.0 - counts[time] / risk
        output.append({"time": time, "events": counts[time],
                       "weighted_risk_set": risk, "cif": 1.0 - surv})
    return output


# ---------------------------------------------------------------------------
# One-covariate proportional hazards: cause-specific Cox and Fine-Gray
# ---------------------------------------------------------------------------

def proportional_hazards_binary(records, causes, cause, method="cause_specific",
                                tol=1e-10, max_iter=50):
    """Fit exp(beta * x) for a single binary covariate x by Newton-Raphson.

    method="cause_specific": Cox partial likelihood, competing events and
    censoring both leave the risk set. method="subdistribution": Fine-Gray
    weighted partial likelihood with the IPCW risk set above. Ties use the
    Breslow approximation. The returned ``model_se`` is the inverse
    information; it is the usual Cox standard error for the cause-specific fit
    but is NOT a valid standard error for the Fine-Gray fit, which needs a
    robust (sandwich) variance that this teaching module does not implement.
    """
    if method not in ("cause_specific", "subdistribution"):
        raise ValueError("method must be cause_specific or subdistribution")
    cleaned = validate(records, causes)
    if cause not in causes:
        raise ValueError("cause must be one of causes")
    if any("x" not in r for r in cleaned):
        raise ValueError("every record needs a binary covariate x")
    d_all = defaultdict(int)
    d_x1 = defaultdict(int)
    for r in cleaned:
        if r["event"] == cause:
            d_all[r["time"]] += 1
            d_x1[r["time"]] += r["x"]
    times = sorted(d_all)
    if not times:
        raise ValueError("no events of the requested cause")
    w0 = _risk_sums(cleaned, cause, method, times, group=0)
    w1 = _risk_sums(cleaned, cause, method, times, group=1)
    table = [(d_all[t], d_x1[t], a, b) for t, a, b in zip(times, w0, w1)]
    beta = 0.0
    iteration = 0
    info = 0.0
    for iteration in range(1, max_iter + 1):
        score = 0.0
        info = 0.0
        for d, dx, r0, r1 in table:
            e1 = r1 * exp(beta)
            p = e1 / (r0 + e1)
            score += dx - d * p
            info += d * p * (1.0 - p)
        if info <= 0:
            raise ValueError("information is zero; covariate does not vary in risk sets")
        step = score / info
        beta += step
        if abs(step) < tol:
            break
    return {"beta": beta, "hazard_ratio": exp(beta), "model_se": 1.0 / sqrt(info),
            "iterations": iteration, "events": sum(t[0] for t in table),
            "method": method}


# ---------------------------------------------------------------------------
# Multi-state Aalen-Johansen
# ---------------------------------------------------------------------------

def validate_histories(histories, states, transitions, start):
    """Check multi-state histories.

    Each history is a dict with ``moves``: a list of (time, to_state) in
    increasing time, starting in ``start``, and ``end``: last follow-up time
    (the absorption time if the last move is into an absorbing state).
    ``transitions`` is a set of allowed (from, to) pairs.
    """
    if not histories:
        raise ValueError("At least one history is required")
    if start not in states:
        raise ValueError("start must be a state")
    for a, b in transitions:
        if a not in states or b not in states or a == b:
            raise ValueError(f"invalid transition {(a, b)}")
    for index, h in enumerate(histories):
        current, last = start, 0.0
        for time, to in h.get("moves", []):
            if not isinstance(time, (int, float)) or not isfinite(time) or time <= last:
                raise ValueError(f"History {index}: move times must increase from 0")
            if (current, to) not in transitions:
                raise ValueError(f"History {index}: transition {(current, to)} not allowed")
            current, last = to, float(time)
        end = h.get("end")
        if not isinstance(end, (int, float)) or not isfinite(end) or end < last or end <= 0:
            raise ValueError(f"History {index}: end must be finite and >= last move")
    return True


def multistate_aalen_johansen(histories, states, transitions, start):
    """State occupation probabilities P(state at t) for a Markov model.

    P(t) = P(t-) (I + dA(t)), with dA_{hj}(t) = d_{hj}(t) / n_h(t), where n_h
    counts units in state h just before t and still under observation.
    Returns one row per transition time with the occupation probabilities and
    the at-risk counts. Markov and independent-censoring assumptions apply.
    """
    validate_histories(histories, states, transitions, start)
    index = {s: i for i, s in enumerate(states)}
    # Build per-unit state intervals.
    events = defaultdict(lambda: defaultdict(int))  # time -> (from,to) -> count
    spells = []  # (state, entry, exit, observed_until)
    for h in histories:
        current, entered = start, 0.0
        for time, to in h.get("moves", []):
            events[float(time)][(current, to)] += 1
            spells.append((current, entered, float(time)))
            current, entered = to, float(time)
        spells.append((current, entered, float(h["end"])))
    entries = {st: sorted(e for st2, e, _ in spells if st2 == st) for st in states}
    exits = {st: sorted(x for st2, _, x in spells if st2 == st) for st in states}
    probs = [0.0] * len(states)
    probs[index[start]] = 1.0
    output = []
    for time in sorted(events):
        # n_h(t): spells with entry < t <= exit.
        n = {st: bisect_left(entries[st], time) - bisect_left(exits[st], time)
             for st in states}
        new = probs[:]
        for (a, b), d in events[time].items():
            flow = probs[index[a]] * d / n[a]
            new[index[a]] -= flow
            new[index[b]] += flow
        probs = new
        row = {"time": time}
        for st in states:
            row[f"p_{st}"] = probs[index[st]]
            row[f"n_{st}"] = n[st]
        output.append(row)
    return output


def transition_records(histories, start, from_state, transitions):
    """Competing-risks records for transitions out of ``from_state``.

    Time is measured from entry into ``from_state``. For the start state that
    is time since the time origin. For a later state it is the sojourn
    ("clock-reset") time, which is the semi-Markov view; a clock-forward
    analysis of a later state would instead need delayed entry (left
    truncation), which this module does not implement. Each unit contributes
    at most one record: the first exit from ``from_state``, or censoring if it
    is still there at last follow-up. ``transitions`` is accepted for
    symmetry with the other multi-state helpers and is not used.
    """
    out = []
    for h in histories:
        current, entered = start, 0.0
        found = False
        for time, to in h.get("moves", []):
            if current == from_state:
                out.append({"time": time - entered, "event": to,
                            **({"x": h["x"]} if "x" in h else {})})
                found = True
                break
            current, entered = to, time
        if not found and current == from_state and h["end"] > entered:
            out.append({"time": h["end"] - entered, "event": CENSORED,
                        **({"x": h["x"]} if "x" in h else {})})
    return out


# ---------------------------------------------------------------------------
# Synthetic data with analytic benchmarks
# ---------------------------------------------------------------------------

def two_stage_occupation(a, w0, b, w1, horizon):
    """Analytic occupation probabilities for the two-stage Markov model.

    States: study (start) -> facilities (rate a) or withdrawn (rate w0);
    facilities -> agreement (rate b) or withdrawn (rate w1). Constant rates,
    no censoring. Returns dict of probabilities at ``horizon``.
    """
    for v in (a, w0, b, w1, horizon):
        if not isinstance(v, (int, float)) or not isfinite(v) or v < 0:
            raise ValueError("rates and horizon must be finite and nonnegative")
    k0, k1 = a + w0, b + w1
    if k0 <= 0 or k1 <= 0:
        raise ValueError("each transient state needs a positive exit rate")
    p0 = exp(-k0 * horizon)
    if abs(k1 - k0) < 1e-12:
        p1 = a * horizon * exp(-k0 * horizon)
        inner = horizon * exp(-k0 * horizon)
    else:
        p1 = a * (exp(-k0 * horizon) - exp(-k1 * horizon)) / (k1 - k0)
        inner = (exp(-k0 * horizon) - exp(-k1 * horizon)) / (k1 - k0)
    agreement = a * b / k1 * ((1.0 - exp(-k0 * horizon)) / k0 - inner)
    withdrawn = 1.0 - p0 - p1 - agreement
    return {"study": p0, "facilities": p1, "agreement": agreement,
            "withdrawn": withdrawn}


def simulate_application_cohort(n=400, seed=2026, window=36.0, large_share=0.4,
                                rates=None, large_withdrawal_multiplier=2.5):
    """Synthetic interconnection cohort with staggered entry and a data cutoff.

    Applications arrive uniformly over ``window`` months; the data are cut
    at month ``window`` (administrative censoring). Each application starts
    in "study" and can move to "facilities" or "withdrawn"; from
    "facilities" it can reach "agreement" or "withdrawn". ``x`` = 1 marks a
    large project, whose withdrawal rates (both stages) are multiplied by
    ``large_withdrawal_multiplier``; its progression rates are unchanged.
    Rates are per month. Returns a list of dicts carrying both views: the
    multi-state history (``moves``, ``end``) and the competing-risks summary
    (``time``, ``event`` in agreement / withdrawal / censored).
    """
    if not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")
    rates = dict(rates or {"a": 0.12, "w0": 0.03, "b": 0.10, "w1": 0.02})
    if set(rates) != {"a", "w0", "b", "w1"}:
        raise ValueError("rates needs keys a, w0, b, w1")
    rng = random.Random(seed)
    cohort = []
    for i in range(n):
        entry = round(rng.uniform(0.0, window), 2)
        follow = round(window - entry, 2)
        x = 1 if rng.random() < large_share else 0
        m = large_withdrawal_multiplier if x else 1.0
        k0 = rates["a"] + m * rates["w0"]
        k1 = rates["b"] + m * rates["w1"]
        t0 = rng.expovariate(k0)
        to0 = "facilities" if rng.random() < rates["a"] / k0 else "withdrawn"
        t1 = rng.expovariate(k1)
        to1 = "agreement" if rng.random() < rates["b"] / k1 else "withdrawn"
        moves = []
        if t0 <= follow:
            moves.append((max(0.001, round(t0, 3)), to0))
            if to0 == "facilities" and t0 + t1 <= follow:
                moves.append((round(t0 + t1, 3), to1))
        if moves and moves[-1][1] in ("agreement", "withdrawn"):
            end = moves[-1][0]
            event = "agreement" if moves[-1][1] == "agreement" else "withdrawal"
        else:
            end = follow
            event = CENSORED
        # Guard against rounding collisions.
        if len(moves) == 2 and moves[1][0] <= moves[0][0]:
            moves[1] = (round(moves[0][0] + 0.001, 3), moves[1][1])
            end = moves[1][0]
        if end <= 0:
            end = 0.001
        cohort.append({"id": f"SYN-{i + 1:04d}", "entry_month": entry, "x": x,
                       "moves": moves, "end": end, "event": event,
                       "time": end})
    return cohort


def simulate_informative_censoring(n=20000, seed=11, horizon=24.0,
                                   easy=(0.10, 0.02, 0.01),
                                   hard=(0.03, 0.04, 0.06), hard_share=0.5):
    """Constant-hazard competing risks with a latent type that drives censoring.

    Each tuple is (agreement rate, withdrawal rate, censoring rate) per month.
    Hard applications progress slowly and are also censored more often (for
    example, records that stop being updated while on hold), so censoring is
    informative about the outcome. Administrative censoring at ``horizon``.
    Returns (records, true_cif) where true_cif is the population agreement
    cumulative incidence at ``horizon`` in the absence of censoring.
    """
    rng = random.Random(seed)
    records = []
    for _ in range(n):
        a, w, c = hard if rng.random() < hard_share else easy
        t_event = rng.expovariate(a + w)
        t_cens = min(rng.expovariate(c) if c > 0 else float("inf"), horizon)
        if t_event <= t_cens:
            event = "agreement" if rng.random() < a / (a + w) else "withdrawal"
            records.append({"time": t_event, "event": event})
        else:
            records.append({"time": t_cens, "event": CENSORED})
    true = 0.0
    for share, (a, w, _) in ((1 - hard_share, easy), (hard_share, hard)):
        true += share * a / (a + w) * (1.0 - exp(-(a + w) * horizon))
    return records, true


def restricted_mean(curve, field, horizon):
    """Area under a right-continuous step curve from 0 to ``horizon``.

    Applied to an event-free curve (value 1 before the first step) this is
    the restricted mean time to disposition.
    """
    area, last_t, last_v = 0.0, 0.0, 1.0
    for row in curve:
        t = row["time"]
        if t > horizon:
            break
        area += last_v * (t - last_t)
        last_t, last_v = t, row[field]
    area += last_v * (horizon - last_t)
    return area


def censoring_bounds(records, causes, cause, horizon):
    """Worst-case bounds on the CIF of ``cause`` at ``horizon``.

    Lower bound: every censored unit is relabeled as having a competing
    event at its censoring time (the first other cause). Upper bound: every
    censored unit is relabeled as having ``cause`` at its censoring time.
    These bounds make no assumption about the censoring mechanism; they are
    usually wide, which is the point: any narrower interval rests on an
    assumption about why records are censored.
    """
    cleaned = validate(records, causes)
    if cause not in causes or len(causes) < 2:
        raise ValueError("need the cause of interest and at least one competing cause")
    other = next(c for c in causes if c != cause)
    field = f"cif_{cause}"

    def relabel(label):
        return [{"time": r["time"], "event": label if r["event"] == CENSORED else r["event"]}
                for r in cleaned]

    lower = value_at(aalen_johansen(relabel(other), causes), horizon, field, default=0.0)
    upper = value_at(aalen_johansen(relabel(cause), causes), horizon, field, default=0.0)
    return lower, upper


# Not implemented here: Gray's test, robust Fine-Gray variance, frailty,
# time-varying covariates and left truncation. Use an established package for
# those and check it against this module on small cases.
