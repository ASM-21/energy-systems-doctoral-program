"""Compute every number used in the Y2-02 Problem Set 8 worked solutions.

Run from this directory:  python ps8_solutions.py
Add --write-cohort to regenerate synthetic_cohort.csv from its seed first.

All data are synthetic. Output is JSON so the solution text can be checked
line by line against it.
"""
import csv
import json
import sys
from math import exp
from pathlib import Path

from event_history import (
    aalen_johansen,
    bootstrap_cif,
    censoring_bounds,
    kaplan_meier,
    multistate_aalen_johansen,
    nelson_aalen,
    proportional_hazards_binary,
    restricted_mean,
    simulate_application_cohort,
    simulate_informative_censoring,
    subdistribution_cif,
    transition_records,
    two_stage_occupation,
    value_at,
)

CAUSES = ("agreement", "withdrawal")
STATES = ("study", "facilities", "agreement", "withdrawn")
TRANSITIONS = {("study", "facilities"), ("study", "withdrawn"),
               ("facilities", "agreement"), ("facilities", "withdrawn")}
RATES = {"a": 0.12, "w0": 0.03, "b": 0.10, "w1": 0.02}
MULTIPLIER = 2.5
COHORT_PATH = Path(__file__).with_name("synthetic_cohort.csv")

# Problem 1 hand example: eight synthetic applications, months since a
# complete application.
TINY = [(3, "withdrawal"), (4, "agreement"), (4, "censored"), (6, "agreement"),
        (7, "withdrawal"), (9, "agreement"), (10, "censored"), (12, "agreement")]

# Problem 6 hand example: six synthetic multi-state histories.
TINY_MULTISTATE = [
    {"id": "A", "moves": [(2, "facilities"), (6, "agreement")], "end": 6},
    {"id": "B", "moves": [(3, "withdrawn")], "end": 3},
    {"id": "C", "moves": [(4, "facilities")], "end": 8},
    {"id": "D", "moves": [(5, "facilities"), (7, "withdrawn")], "end": 7},
    {"id": "E", "moves": [], "end": 6},
    {"id": "F", "moves": [(1, "facilities"), (9, "agreement")], "end": 9},
]


def write_cohort_csv(cohort, path):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["application_id", "data_type", "entry_month",
                         "large_project", "months_to_facilities_study",
                         "months_to_exit_or_cutoff", "final_status"])
        for row in cohort:
            fac = next((t for t, s in row["moves"] if s == "facilities"), "")
            writer.writerow([row["id"], "synthetic", f"{row['entry_month']:.2f}",
                             row["x"], fac, row["end"], row["event"]])


def load_cohort_csv(path):
    cohort = []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            if row["data_type"] != "synthetic":
                raise ValueError("this lab accepts the synthetic cohort only")
            end = float(row["months_to_exit_or_cutoff"])
            moves = []
            if row["months_to_facilities_study"]:
                moves.append((float(row["months_to_facilities_study"]), "facilities"))
            status = row["final_status"]
            if status == "agreement":
                moves.append((end, "agreement"))
            elif status == "withdrawal":
                moves.append((end, "withdrawn"))
            cohort.append({"id": row["application_id"],
                           "entry_month": float(row["entry_month"]),
                           "x": int(row["large_project"]), "moves": moves,
                           "end": end, "time": end, "event": status})
    return cohort


def r(value, digits=4):
    return round(value, digits)


def value_and_n(curve, time):
    row = next(row for row in curve if row["time"] == time)
    return row["survival"], row["at_risk"]


def true_cause_specific_hr(t):
    """Analytic agreement cause-specific hazard ratio, large vs small, at t.

    The agreement hazard among undisposed applications is b times the share
    of them in the facilities stage, and that share differs by group.
    """
    def share(w0, w1):
        p = two_stage_occupation(RATES["a"], w0, RATES["b"], w1, t)
        return p["facilities"] / (p["study"] + p["facilities"])
    return share(MULTIPLIER * RATES["w0"], MULTIPLIER * RATES["w1"]) / share(RATES["w0"], RATES["w1"])


def tiny_example():
    recs = [{"time": t, "event": e} for t, e in TINY]
    overall = kaplan_meier(recs, CAUSES)
    naive = kaplan_meier(recs, CAUSES, ["agreement"])
    aj = aalen_johansen(recs, CAUSES)
    sub = subdistribution_cif(recs, CAUSES, "agreement")
    # Problem 1.3: the same data if the month-4 censoring came first.
    censor_first = [{"time": 3.999 if (t, e) == (4, "censored") else t, "event": e}
                    for t, e in TINY]
    alt = kaplan_meier(censor_first, CAUSES)
    return {
        "censoring_first_at_month_4": {
            "n_at_4": value_and_n(alt, 4.0)[1], "S_4": r(value_and_n(alt, 4.0)[0])},
        "overall_km": [{"t": row["time"], "n": row["at_risk"], "d": row["events"],
                        "S": r(row["survival"]), "greenwood_se": r(row["greenwood_se"])}
                       for row in overall],
        "one_minus_km_agreement": [{"t": row["time"], "n": row["at_risk"],
                                    "value": r(row["one_minus_survival"])} for row in naive],
        "aalen_johansen": [{"t": row["time"], "n": row["at_risk"],
                            "event_free": r(row["event_free"]),
                            "cif_agreement": r(row["cif_agreement"]),
                            "cif_withdrawal": r(row["cif_withdrawal"])} for row in aj],
        "subdistribution_product_limit": [{"t": row["time"],
                                           "weighted_risk_set": r(row["weighted_risk_set"]),
                                           "cif": r(row["cif"])} for row in sub],
        "nelson_aalen_agreement": [{"t": row["time"], "H": r(row["cumulative_hazard"])}
                                   for row in nelson_aalen(recs, CAUSES, "agreement")],
    }


def cohort_analysis(cohort):
    aj = aalen_johansen(cohort, CAUSES)
    naive = kaplan_meier(cohort, CAUSES, ["agreement"])
    out = {
        "n": len(cohort),
        "large_projects": sum(row["x"] for row in cohort),
        "final_status_counts": {k: sum(1 for row in cohort if row["event"] == k)
                                for k in ("agreement", "withdrawal", "censored")},
        "at_risk": {str(h): sum(1 for row in cohort if row["time"] >= h)
                    for h in (6, 12, 24, 30)},
    }
    for h in (12, 24):
        out[f"h{h}"] = {
            "aj_cif_agreement": r(value_at(aj, h, "cif_agreement", 0.0)),
            "aj_cif_withdrawal": r(value_at(aj, h, "cif_withdrawal", 0.0)),
            "aj_event_free": r(value_at(aj, h, "event_free", 1.0)),
            "one_minus_km_agreement": r(value_at(naive, h, "one_minus_survival", 0.0)),
            "by_group_aj_cif_agreement": {
                str(x): r(value_at(aalen_johansen([row for row in cohort if row["x"] == x], CAUSES),
                                   h, "cif_agreement", 0.0)) for x in (0, 1)},
        }
    lo, hi = bootstrap_cif(cohort, CAUSES, "agreement", 24, reps=500, seed=3)
    out["h24"]["bootstrap_95_agreement"] = [r(lo), r(hi)]
    out["h24"]["by_group_bootstrap_95_agreement"] = {
        str(x): [r(v) for v in bootstrap_cif([row for row in cohort if row["x"] == x],
                                             CAUSES, "agreement", 24, reps=500, seed=3)]
        for x in (0, 1)}
    out["h24"]["one_minus_km_minus_aj_agreement"] = r(
        out["h24"]["one_minus_km_agreement"] - out["h24"]["aj_cif_agreement"])
    closed = [row for row in cohort if row["event"] != "censored"]
    out["complete_case_share_agreement_among_closed"] = r(
        sum(1 for row in closed if row["event"] == "agreement") / len(closed))
    out["h24"]["worst_case_bounds_agreement"] = [
        r(v) for v in censoring_bounds(cohort, CAUSES, "agreement", 24)]
    out["restricted_mean_months_undisposed_24"] = r(restricted_mean(aj, "event_free", 24), 2)
    early = [row for row in cohort if row["entry_month"] < 18]
    late = [row for row in cohort if row["entry_month"] >= 18]
    out["entry_halves_h12_aj_cif_agreement"] = {
        "entry_before_18": r(value_at(aalen_johansen(early, CAUSES), 12, "cif_agreement", 0.0)),
        "entry_18_or_later": r(value_at(aalen_johansen(late, CAUSES), 12, "cif_agreement", 0.0)),
        "n_early": len(early), "n_late": len(late),
    }
    out["hazard_ratios_large_vs_small"] = {}
    for cause in CAUSES:
        cs = proportional_hazards_binary(cohort, CAUSES, cause, "cause_specific")
        sd = proportional_hazards_binary(cohort, CAUSES, cause, "subdistribution")
        out["hazard_ratios_large_vs_small"][cause] = {
            "cause_specific_hr": r(cs["hazard_ratio"], 3),
            "cause_specific_se_log_hr": r(cs["model_se"], 3),
            "cause_specific_95ci": [r(exp(cs["beta"] - 1.96 * cs["model_se"]), 3),
                                    r(exp(cs["beta"] + 1.96 * cs["model_se"]), 3)],
            "subdistribution_hr": r(sd["hazard_ratio"], 3),
            "events": cs["events"],
        }
    ms = multistate_aalen_johansen(cohort, STATES, TRANSITIONS, "study")
    out["multistate_occupation"] = {
        str(h): {s: r(value_at(ms, h, f"p_{s}", 1.0 if s == "study" else 0.0))
                 for s in STATES} for h in (12, 24)}
    out["transition_hazard_ratios_large_vs_small"] = {}
    for from_state, targets in (("study", ("facilities", "withdrawn")),
                                ("facilities", ("agreement", "withdrawn"))):
        recs = transition_records(cohort, "study", from_state, TRANSITIONS)
        for target in targets:
            fit = proportional_hazards_binary(recs, targets, target, "cause_specific")
            out["transition_hazard_ratios_large_vs_small"][f"{from_state}->{target}"] = {
                "hr": r(fit["hazard_ratio"], 3), "se_log_hr": r(fit["model_se"], 3),
                "events": fit["events"]}
    return out


def benchmarks():
    small = two_stage_occupation(RATES["a"], RATES["w0"], RATES["b"], RATES["w1"], 24)
    large = two_stage_occupation(RATES["a"], MULTIPLIER * RATES["w0"], RATES["b"],
                                 MULTIPLIER * RATES["w1"], 24)
    mix = {k: 0.6 * small[k] + 0.4 * large[k] for k in small}
    big = simulate_application_cohort(n=40000, seed=5)
    aj = aalen_johansen(big, CAUSES)
    ms = multistate_aalen_johansen(big, STATES, TRANSITIONS, "study")
    hr = {c: {"cause_specific": r(proportional_hazards_binary(big, CAUSES, c, "cause_specific")
                                  ["hazard_ratio"], 3),
              "subdistribution": r(proportional_hazards_binary(big, CAUSES, c, "subdistribution")
                                   ["hazard_ratio"], 3)} for c in CAUSES}
    informative, truth = simulate_informative_censoring()
    noninformative, truth2 = simulate_informative_censoring(
        easy=(0.10, 0.02, 0.03), hard=(0.03, 0.04, 0.03))
    return {
        "analytic_h24": {"small": {k: r(v) for k, v in small.items()},
                         "large": {k: r(v) for k, v in large.items()},
                         "population_mix_40pct_large": {k: r(v) for k, v in mix.items()}},
        "n40000_h24": {"aj_cif_agreement": r(value_at(aj, 24, "cif_agreement", 0.0)),
                       "multistate_p_agreement": r(value_at(ms, 24, "p_agreement", 0.0)),
                       "hazard_ratios": hr,
                       "agreement_cause_specific_se_log_hr": r(proportional_hazards_binary(
                           big, CAUSES, "agreement", "cause_specific")["model_se"], 4)},
        "true_agreement_cause_specific_hr_at_month": {
            str(t): r(true_cause_specific_hr(t), 3) for t in (1, 6, 12, 24)},
        "informative_censoring_h24": {
            "true_cif_agreement": r(truth),
            "aj_with_informative_censoring": r(value_at(aalen_johansen(informative, CAUSES),
                                                        24, "cif_agreement", 0.0)),
            "aj_with_equal_censoring_rates": r(value_at(aalen_johansen(noninformative, CAUSES),
                                                        24, "cif_agreement", 0.0)),
            "true_cif_equal_censoring_case": r(truth2),
        },
    }


def tiny_multistate():
    ms = multistate_aalen_johansen(TINY_MULTISTATE, STATES, TRANSITIONS, "study")
    return [{"t": row["time"], **{f"n_{s}": row[f"n_{s}"] for s in ("study", "facilities")},
             **{s: r(row[f"p_{s}"]) for s in STATES}} for row in ms]


def main(argv):
    if "--write-cohort" in argv:
        write_cohort_csv(simulate_application_cohort(n=400, seed=2026), COHORT_PATH)
    cohort = load_cohort_csv(COHORT_PATH)
    result = {
        "synthetic_data_only": True,
        "problem_1_tiny_example": tiny_example(),
        "cohort": cohort_analysis(cohort),
        "problem_6_tiny_multistate": tiny_multistate(),
        "benchmarks": benchmarks(),
    }
    print(json.dumps(result, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
