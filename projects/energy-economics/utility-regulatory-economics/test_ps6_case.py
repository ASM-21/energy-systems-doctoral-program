"""Checks on the synthetic Problem Set 6 case: reconciliation, neutrality, reproducibility."""
import math
import unittest

import ps6_case
from bill_distributions import annual_bill, sample_customers
from cost_allocators import DEMAND_METHODS

TOTAL_RR = sum(ps6_case.POOLS.values())


class AllocationCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.alloc = ps6_case.allocation_results()

    def test_class_energy_matches_inputs(self):
        det = self.alloc["determinants"]
        for c, mwh in ps6_case.ANNUAL_ENERGY_MWH.items():
            self.assertAlmostEqual(det["classes"][c]["energy_mwh"], mwh, delta=1e-3)

    def test_every_grid_cell_reconciles_to_revenue_requirement(self):
        grid = self.alloc["class_totals_grid"]
        self.assertEqual(len(grid), len(DEMAND_METHODS) * len(ps6_case.CLASSIFICATIONS))
        for key, totals in grid.items():
            self.assertAlmostEqual(sum(totals.values()), TOTAL_RR, delta=1e-3, msg=key)

    def test_large_power_unaffected_by_secondary_classification(self):
        grid = self.alloc["class_totals_grid"]
        for m in DEMAND_METHODS:
            values = [grid[f"{m}|{k}"]["large_power"] for k in ps6_case.CLASSIFICATIONS]
            self.assertTrue(all(math.isclose(v, values[0], rel_tol=1e-12) for v in values))

    def test_more_customer_classification_shifts_cost_to_residential(self):
        grid = self.alloc["class_totals_grid"]
        for m in DEMAND_METHODS:
            res = [grid[f"{m}|{k}"]["residential"] for k in ("all_demand", "zero_intercept", "minimum_system")]
            self.assertLess(res[0], res[1])
            self.assertLess(res[1], res[2])


class BillCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.alloc = ps6_case.allocation_results()
        cls.bills = ps6_case.bill_results(cls.alloc)

    def test_current_tariff_recovers_class_revenue_per_customer(self):
        customers = sample_customers(**ps6_case.BILL_SAMPLE)
        mean_bill = sum(annual_bill(c, self.bills["current_tariff"]) for c in customers) / len(customers)
        self.assertAlmostEqual(mean_bill, self.bills["class_revenue_per_customer_base"], places=6)

    def test_revenue_neutral_scenarios(self):
        for name in ("B_higher_fixed_charge_revenue_neutral", "D_residential_demand_charge_revenue_neutral"):
            self.assertAlmostEqual(self.bills["scenarios"][name]["mean_change"], 0.0, places=6)

    def test_fixed_charge_increase_raises_bills_below_mean_usage(self):
        b = self.bills["scenarios"]["B_higher_fixed_charge_revenue_neutral"]
        self.assertAlmostEqual(b["breakeven_kwh"], self.bills["sample_mean_kwh"], places=6)
        self.assertAlmostEqual(b["share_rising"], self.bills["share_below_mean_kwh"], places=12)

    def test_reproducible(self):
        self.assertEqual(ps6_case.bill_results(self.alloc), self.bills)


class DeferralCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.res = ps6_case.deferral_results(n_paths=4_000, seed=11)

    def test_ordering(self):
        r = self.res
        opt = r["optimal"]["optimal_expected_cost"]
        self.assertLessEqual(opt, r["best_constant_trigger"]["expected_cost"] + 1e-6)
        self.assertLessEqual(opt, r["deterministic_plan"]["expected_cost_under_uncertainty"] + 1e-6)
        self.assertLessEqual(opt, r["optimal"]["build_now_cost"] + 1e-6)
        self.assertGreater(r["value_of_flexibility"], 0)

    def test_monte_carlo_within_four_standard_errors(self):
        mc = self.res["monte_carlo_optimal_policy"]
        gap = abs(mc["mean_cost"] - self.res["optimal"]["optimal_expected_cost"])
        self.assertLess(gap, 4 * mc["standard_error"])

    def test_no_flexibility_value_without_spread(self):
        s = self.res["sensitivities"]["spread_0.000"]
        self.assertAlmostEqual(s["value_of_flexibility"], 0.0, delta=1e-6)


if __name__ == "__main__":
    unittest.main()
