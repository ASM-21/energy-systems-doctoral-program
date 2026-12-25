"""Tests for event_history.py and the Problem Set 8 solution script.

Every hand-calculated value below is also derived in the Problem Set 8
worked solutions. All data are synthetic.
"""
import math
import random
import unittest
from pathlib import Path

from event_history import (
    CENSORED,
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
    validate,
    validate_histories,
    value_at,
)
import ps8_solutions

CAUSES = ("agreement", "withdrawal")
STATES = ps8_solutions.STATES
TRANSITIONS = ps8_solutions.TRANSITIONS


def tiny():
    return [{"time": t, "event": e} for t, e in ps8_solutions.TINY]


def by_time(curve):
    return {row["time"]: row for row in curve}


class HandExampleTests(unittest.TestCase):
    def test_overall_kaplan_meier_and_greenwood(self):
        km = by_time(kaplan_meier(tiny(), CAUSES))
        self.assertAlmostEqual(km[3.0]["survival"], 7 / 8)
        self.assertAlmostEqual(km[4.0]["survival"], 0.75)
        self.assertAlmostEqual(km[6.0]["survival"], 0.6)
        self.assertAlmostEqual(km[9.0]["survival"], 0.3)
        self.assertAlmostEqual(km[10.0]["survival"], 0.3)
        self.assertAlmostEqual(km[12.0]["survival"], 0.0)
        self.assertAlmostEqual(km[3.0]["greenwood_se"], 0.875 * math.sqrt(1 / 56))
        self.assertEqual(km[4.0]["at_risk"], 7)
        self.assertEqual(km[6.0]["at_risk"], 5)

    def test_aalen_johansen_hand_values(self):
        aj = by_time(aalen_johansen(tiny(), CAUSES))
        self.assertAlmostEqual(aj[4.0]["cif_agreement"], 0.125)
        self.assertAlmostEqual(aj[6.0]["cif_agreement"], 0.275)
        self.assertAlmostEqual(aj[7.0]["cif_withdrawal"], 0.275)
        self.assertAlmostEqual(aj[9.0]["cif_agreement"], 0.425)
        self.assertAlmostEqual(aj[12.0]["cif_agreement"], 0.725)
        self.assertAlmostEqual(aj[12.0]["event_free"], 0.0)

    def test_event_free_equals_all_cause_kaplan_meier(self):
        aj = aalen_johansen(tiny(), CAUSES)
        km = kaplan_meier(tiny(), CAUSES)
        for a, k in zip(aj, km):
            self.assertAlmostEqual(a["event_free"], k["survival"])
            total = a["cif_agreement"] + a["cif_withdrawal"] + a["event_free"]
            self.assertAlmostEqual(total, 1.0)

    def test_one_minus_km_overstates_cause_specific_probability(self):
        naive = by_time(kaplan_meier(tiny(), CAUSES, ["agreement"]))
        aj = by_time(aalen_johansen(tiny(), CAUSES))
        self.assertAlmostEqual(naive[4.0]["one_minus_survival"], 1 / 7)
        self.assertAlmostEqual(naive[6.0]["one_minus_survival"], 1 - (6 / 7) * (4 / 5))
        self.assertAlmostEqual(naive[12.0]["one_minus_survival"], 1.0)
        for t in (4.0, 6.0, 9.0, 12.0):
            self.assertGreater(naive[t]["one_minus_survival"], aj[t]["cif_agreement"])

    def test_nelson_aalen(self):
        na = by_time(nelson_aalen(tiny(), CAUSES, "agreement"))
        self.assertAlmostEqual(na[4.0]["cumulative_hazard"], 1 / 7)
        self.assertAlmostEqual(na[6.0]["cumulative_hazard"], 1 / 7 + 1 / 5)
        self.assertAlmostEqual(na[12.0]["cumulative_hazard"], 1 / 7 + 1 / 5 + 1 / 3 + 1)

    def test_subdistribution_product_limit_reproduces_aalen_johansen(self):
        sub = by_time(subdistribution_cif(tiny(), CAUSES, "agreement"))
        aj = aalen_johansen(tiny(), CAUSES)
        self.assertAlmostEqual(sub[4.0]["weighted_risk_set"], 8.0)
        self.assertAlmostEqual(sub[6.0]["weighted_risk_set"], 5 + 5 / 6)
        for t, row in sub.items():
            self.assertAlmostEqual(row["cif"], value_at(aj, t, "cif_agreement"))

    def test_restricted_mean(self):
        aj = aalen_johansen(tiny(), CAUSES)
        # Area under the event-free step curve to month 6:
        # 3 * 1 + 1 * 0.875 + 2 * 0.75 = 5.375.
        self.assertAlmostEqual(restricted_mean(aj, "event_free", 6), 5.375)
        self.assertAlmostEqual(restricted_mean([], "event_free", 5), 5.0)


class SubdistributionAndRegressionTests(unittest.TestCase):
    def setUp(self):
        self.cohort = simulate_application_cohort(n=600, seed=9)

    def test_subdistribution_matches_aj_on_simulated_cohort(self):
        aj = aalen_johansen(self.cohort, CAUSES)
        for cause in CAUSES:
            for row in subdistribution_cif(self.cohort, CAUSES, cause):
                self.assertAlmostEqual(row["cif"],
                                       value_at(aj, row["time"], f"cif_{cause}"),
                                       places=10)

    def test_fine_gray_equals_cox_without_competing_events(self):
        rng = random.Random(4)
        records = []
        for _ in range(300):
            x = rng.randint(0, 1)
            t = rng.expovariate(0.1 * (2.0 if x else 1.0))
            c = rng.uniform(0, 20)
            records.append({"time": min(t, c), "x": x,
                            "event": "agreement" if t <= c else CENSORED})
        cs = proportional_hazards_binary(records, CAUSES, "agreement", "cause_specific")
        sd = proportional_hazards_binary(records, CAUSES, "agreement", "subdistribution")
        self.assertAlmostEqual(cs["beta"], sd["beta"], places=10)

    def test_cause_specific_hazard_ratio_recovers_truth(self):
        rng = random.Random(12)
        records = []
        for _ in range(8000):
            x = rng.randint(0, 1)
            a, w = 0.08, 0.04 * (2.5 if x else 1.0)
            t = rng.expovariate(a + w)
            c = rng.uniform(0, 30)
            if t <= c:
                event = "agreement" if rng.random() < a / (a + w) else "withdrawal"
                records.append({"time": t, "event": event, "x": x})
            else:
                records.append({"time": c, "event": CENSORED, "x": x})
        wd = proportional_hazards_binary(records, CAUSES, "withdrawal")
        ag = proportional_hazards_binary(records, CAUSES, "agreement")
        sd = proportional_hazards_binary(records, CAUSES, "agreement", "subdistribution")
        self.assertAlmostEqual(wd["hazard_ratio"], 2.5, delta=0.2)
        self.assertAlmostEqual(ag["hazard_ratio"], 1.0, delta=0.1)
        # A higher competing hazard lowers the agreement CIF, so the
        # subdistribution hazard ratio falls below one.
        self.assertLess(sd["hazard_ratio"], 0.85)

    def test_regression_input_checks(self):
        with self.assertRaises(ValueError):
            proportional_hazards_binary(tiny(), CAUSES, "agreement")
        with self.assertRaises(ValueError):
            proportional_hazards_binary(self.cohort, CAUSES, "agreement", "logit")

    def test_bootstrap_interval(self):
        lo, hi = bootstrap_cif(self.cohort, CAUSES, "agreement", 24, reps=100, seed=2)
        point = value_at(aalen_johansen(self.cohort, CAUSES), 24, "cif_agreement")
        self.assertLess(lo, point)
        self.assertGreater(hi, point)
        self.assertEqual((lo, hi), bootstrap_cif(self.cohort, CAUSES, "agreement", 24,
                                                 reps=100, seed=2))
        with self.assertRaises(ValueError):
            bootstrap_cif(self.cohort, CAUSES, "agreement", 24, reps=5)


class MultiStateTests(unittest.TestCase):
    def test_tiny_multistate_hand_values(self):
        ms = by_time(multistate_aalen_johansen(ps8_solutions.TINY_MULTISTATE, STATES,
                                               TRANSITIONS, "study"))
        self.assertAlmostEqual(ms[1.0]["p_facilities"], 1 / 6)
        self.assertAlmostEqual(ms[3.0]["p_withdrawn"], 1 / 6)
        self.assertEqual(ms[6.0]["n_facilities"], 4)
        self.assertAlmostEqual(ms[6.0]["p_agreement"], 1 / 6)
        self.assertAlmostEqual(ms[9.0]["p_agreement"], 0.5)
        self.assertAlmostEqual(ms[9.0]["p_study"], 1 / 6)
        for row in ms.values():
            self.assertAlmostEqual(sum(row[f"p_{s}"] for s in STATES), 1.0)

    def test_direct_exits_reduce_to_competing_risks(self):
        histories = [{"moves": [(t, "withdrawn" if e == "withdrawal" else "agreement")],
                      "end": t} if e != CENSORED else {"moves": [], "end": t}
                     for t, e in ps8_solutions.TINY]
        transitions = {("study", "agreement"), ("study", "withdrawn")}
        ms = multistate_aalen_johansen(histories, ("study", "agreement", "withdrawn"),
                                       transitions, "study")
        aj = aalen_johansen(tiny(), CAUSES)
        for row in ms:
            self.assertAlmostEqual(row["p_agreement"],
                                   value_at(aj, row["time"], "cif_agreement"))

    def test_multistate_matches_analytic_occupation(self):
        cohort = simulate_application_cohort(n=20000, seed=8, window=200.0,
                                             large_share=0.0)
        ms = multistate_aalen_johansen(cohort, STATES, TRANSITIONS, "study")
        rates = ps8_solutions.RATES
        truth = two_stage_occupation(rates["a"], rates["w0"], rates["b"], rates["w1"], 24)
        for state in STATES:
            self.assertAlmostEqual(value_at(ms, 24, f"p_{state}"), truth[state], delta=0.012)

    def test_two_stage_occupation_identities(self):
        p = two_stage_occupation(0.12, 0.03, 0.10, 0.02, 24)
        self.assertAlmostEqual(sum(p.values()), 1.0)
        self.assertAlmostEqual(p["study"], math.exp(-0.15 * 24))
        equal = two_stage_occupation(0.1, 0.05, 0.1, 0.05, 10)
        near = two_stage_occupation(0.1, 0.05, 0.1, 0.05 + 1e-7, 10)
        for state in equal:
            self.assertAlmostEqual(equal[state], near[state], places=5)
        with self.assertRaises(ValueError):
            two_stage_occupation(0, 0, 0.1, 0.1, 5)

    def test_transition_records(self):
        recs = transition_records(ps8_solutions.TINY_MULTISTATE, "study", "facilities",
                                  TRANSITIONS)
        # A: 2->6 agreement (4); C: in facilities 4..8 censored (4);
        # D: 5->7 withdrawn (2); F: 1->9 agreement (8).
        self.assertEqual(sorted((r["time"], r["event"]) for r in recs),
                         [(2, "withdrawn"), (4, "agreement"), (4, CENSORED),
                          (8, "agreement")])

    def test_history_validation(self):
        with self.assertRaises(ValueError):
            multistate_aalen_johansen([{"moves": [(2, "agreement")], "end": 2}],
                                      STATES, TRANSITIONS, "study")
        with self.assertRaises(ValueError):
            multistate_aalen_johansen([{"moves": [(3, "facilities")], "end": 2}],
                                      STATES, TRANSITIONS, "study")


class CensoringAndDataTests(unittest.TestCase):
    def test_informative_censoring_biases_aalen_johansen(self):
        records, truth = simulate_informative_censoring()
        biased = value_at(aalen_johansen(records, CAUSES), 24, "cif_agreement")
        self.assertGreater(biased - truth, 0.03)
        fair, truth2 = simulate_informative_censoring(easy=(0.10, 0.02, 0.03),
                                                      hard=(0.03, 0.04, 0.03))
        self.assertAlmostEqual(value_at(aalen_johansen(fair, CAUSES), 24, "cif_agreement"),
                               truth2, delta=0.015)

    def test_censoring_bounds(self):
        lo, hi = censoring_bounds(tiny(), CAUSES, "agreement", 12)
        point = value_at(aalen_johansen(tiny(), CAUSES), 12, "cif_agreement")
        # Two censored records (months 4 and 10) of eight: the bounds move
        # each into withdrawal or agreement; four of eight records are agreements.
        self.assertAlmostEqual(lo, 4 / 8)
        self.assertAlmostEqual(hi, 6 / 8)
        self.assertLessEqual(lo, point)
        self.assertLessEqual(point, hi)
        with self.assertRaises(ValueError):
            censoring_bounds(tiny(), ("agreement",), "agreement", 12)

    def test_cohort_csv_is_synthetic_and_reproducible(self):
        loaded = ps8_solutions.load_cohort_csv(ps8_solutions.COHORT_PATH)
        regenerated = simulate_application_cohort(n=400, seed=2026)
        self.assertEqual(len(loaded), 400)
        for a, b in zip(loaded, regenerated):
            self.assertEqual(a["id"], b["id"])
            self.assertEqual(a["event"], b["event"])
            self.assertAlmostEqual(a["time"], b["time"])
            self.assertEqual(a["moves"], [(float(t), s) for t, s in b["moves"]])
        validate(loaded, CAUSES)
        validate_histories(loaded, STATES, TRANSITIONS, "study")

    def test_validation_errors(self):
        with self.assertRaises(ValueError):
            validate([], CAUSES)
        with self.assertRaises(ValueError):
            validate([{"time": 1, "event": "agreement"}], ("agreement", CENSORED))
        with self.assertRaises(ValueError):
            validate([{"time": 0, "event": "agreement"}], CAUSES)
        with self.assertRaises(ValueError):
            validate([{"time": True, "event": "agreement"}], CAUSES)
        with self.assertRaises(ValueError):
            validate([{"time": 1, "event": "denial"}], CAUSES)
        with self.assertRaises(ValueError):
            validate([{"time": 1, "event": "agreement", "x": 2}], CAUSES)
        with self.assertRaises(ValueError):
            kaplan_meier(tiny(), CAUSES, ["denial"])
        with self.assertRaises(ValueError):
            value_at([{"time": 2, "v": 1}], 1, "v")


if __name__ == "__main__":
    unittest.main()
