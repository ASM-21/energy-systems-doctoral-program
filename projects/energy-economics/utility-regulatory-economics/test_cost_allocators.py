import math
import statistics
import unittest

from cost_allocators import (DEMAND_METHODS, HOURS_PER_YEAR, allocate_with_factors, class_load_determinants,
                             demand_allocator, energy_allocator, minimum_system_split, month_of_hour,
                             weighted_customer_allocator, zero_intercept_split)
from ps6_case import (CLASSES, CLASSIFICATIONS, POOLS, TRANSFORMER_COUNT, TRANSFORMER_KVA,
                      TRANSFORMER_UNIT_COST, class_revenue_responsibility, synthetic_class_loads)


class DeterminantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loads = synthetic_class_loads()
        cls.det = class_load_determinants(cls.loads)

    def test_month_index(self):
        months = month_of_hour()
        self.assertEqual(len(months), HOURS_PER_YEAR)
        self.assertEqual(months[0], 0)
        self.assertEqual(months[31 * 24 - 1], 0)
        self.assertEqual(months[31 * 24], 1)
        self.assertEqual(months[-1], 11)

    def test_determinants_match_brute_force(self):
        months = month_of_hour()
        system = [sum(self.loads[c][t] for c in CLASSES) for t in range(HOURS_PER_YEAR)]
        peak = system.index(max(system))
        monthly = {}
        for m in range(12):
            hours = [t for t in range(HOURS_PER_YEAR) if months[t] == m]
            monthly[m] = max(hours, key=lambda t: system[t])
        top4 = sorted(monthly, key=lambda m: system[monthly[m]], reverse=True)[:4]
        for c in CLASSES:
            d = self.det["classes"][c]
            self.assertAlmostEqual(d["ncp_mw"], max(self.loads[c]))
            self.assertAlmostEqual(d["cp1_mw"], self.loads[c][peak])
            self.assertAlmostEqual(d["cp12_mw"], statistics.fmean(self.loads[c][monthly[m]] for m in range(12)))
            self.assertAlmostEqual(d["cp4_mw"], statistics.fmean(self.loads[c][monthly[m]] for m in top4))
            self.assertLessEqual(d["cp1_mw"], d["ncp_mw"] + 1e-9)
        self.assertEqual(self.det["system"]["cp_months"], sorted(top4))
        self.assertAlmostEqual(sum(self.det["classes"][c]["cp1_mw"] for c in CLASSES), self.det["system"]["peak_mw"])
        self.assertAlmostEqual(self.det["system"]["energy_mwh"], 10_000_000, places=3)

    def test_every_allocator_sums_to_one(self):
        for method in DEMAND_METHODS:
            shares = demand_allocator(self.det, method)
            self.assertAlmostEqual(sum(shares.values()), 1.0, places=12)
            self.assertTrue(all(v > 0 for v in shares.values()))
        self.assertAlmostEqual(sum(energy_allocator(self.det).values()), 1.0, places=12)

    def test_average_and_excess_formula(self):
        cls, lf = self.det["classes"], self.det["system"]["load_factor"]
        avg_total = sum(cls[c]["average_mw"] for c in CLASSES)
        exc_total = sum(cls[c]["ncp_mw"] - cls[c]["average_mw"] for c in CLASSES)
        shares = demand_allocator(self.det, "AE")
        for c in CLASSES:
            expected = lf * cls[c]["average_mw"] / avg_total + (1 - lf) * (cls[c]["ncp_mw"] - cls[c]["average_mw"]) / exc_total
            self.assertAlmostEqual(shares[c], expected, places=12)

    def test_average_and_excess_special_cases(self):
        base = synthetic_class_loads()["residential"]
        scaled = {"a": base, "b": [2 * v for v in base]}
        det = class_load_determinants(scaled)
        ae = demand_allocator(det, "AE")
        for method in ("NCP", "1CP"):
            shares = demand_allocator(det, method)
            for c in ("a", "b"):
                self.assertAlmostEqual(ae[c], shares[c], places=12)
                self.assertAlmostEqual(ae[c], (1, 2)[c == "b"] / 3, places=12)
        flat = {"a": [1.0] * HOURS_PER_YEAR, "b": [3.0] * HOURS_PER_YEAR}
        ae_flat = demand_allocator(class_load_determinants(flat), "AE")
        self.assertAlmostEqual(ae_flat["a"], 0.25)

    def test_subset_allocation(self):
        shares = demand_allocator(self.det, "NCP", ["residential", "small_commercial"])
        self.assertEqual(set(shares), {"residential", "small_commercial"})
        self.assertAlmostEqual(sum(shares.values()), 1.0)
        with self.assertRaises(ValueError):
            demand_allocator(self.det, "NCP", ["missing"])
        with self.assertRaises(ValueError):
            demand_allocator(self.det, "2CP")

    def test_invalid_loads(self):
        with self.assertRaises(ValueError):
            class_load_determinants({})
        with self.assertRaises(ValueError):
            class_load_determinants({"a": [1.0] * 10, "b": [1.0] * 11}, month_index=[0] * 10)
        with self.assertRaises(ValueError):
            class_load_determinants({"a": [1.0, -1.0]}, month_index=[0, 0])


class ClassificationTests(unittest.TestCase):
    def test_minimum_system_by_hand(self):
        split = minimum_system_split([10, 25], [1_000, 2_000], [3, 1])
        self.assertAlmostEqual(split["total_cost"], 5_000)
        self.assertAlmostEqual(split["customer_cost"], 4_000)
        self.assertAlmostEqual(split["customer_fraction"], 0.8)

    def test_zero_intercept_recovers_exact_line(self):
        sizes, counts = [10, 25, 50, 100], [5, 3, 2, 1]
        costs = [900 + 30 * s for s in sizes]
        split = zero_intercept_split(sizes, costs, counts)
        self.assertAlmostEqual(split["customer_unit_cost"], 900, places=8)
        self.assertAlmostEqual(split["slope_per_size_unit"], 30, places=10)
        self.assertAlmostEqual(split["customer_cost"], 900 * 11, places=6)

    def test_zero_intercept_matches_expanded_regression(self):
        sizes, costs, counts = [10, 25, 50, 75], [1_180, 1_700, 2_380, 3_120], [9, 22, 18, 6]
        xs = [s for s, n in zip(sizes, counts) for _ in range(n)]
        ys = [c for c, n in zip(costs, counts) for _ in range(n)]
        fit = statistics.linear_regression(xs, ys)
        split = zero_intercept_split(sizes, costs, counts)
        self.assertAlmostEqual(split["customer_unit_cost"], fit.intercept, places=8)
        self.assertAlmostEqual(split["slope_per_size_unit"], fit.slope, places=10)

    def test_case_ordering_of_classification(self):
        zi = zero_intercept_split(TRANSFORMER_KVA, TRANSFORMER_UNIT_COST, TRANSFORMER_COUNT)
        ms = minimum_system_split(TRANSFORMER_KVA, TRANSFORMER_UNIT_COST, TRANSFORMER_COUNT)
        self.assertLess(zi["customer_fraction"], ms["customer_fraction"])
        self.assertAlmostEqual(ms["customer_cost"], 1_180 * 60_000)

    def test_negative_intercept_clipped(self):
        split = zero_intercept_split([10, 20], [0, 1_000], [1, 1])
        self.assertEqual(split["customer_cost"], 0.0)
        with self.assertRaises(ValueError):
            zero_intercept_split([10, 10], [1, 2], [1, 1])
        with self.assertRaises(ValueError):
            minimum_system_split([], [], [])


class ReconciliationTests(unittest.TestCase):
    def test_every_allocator_reconciles_to_revenue_requirement(self):
        det = class_load_determinants(synthetic_class_loads())
        total = sum(POOLS.values())
        for method in DEMAND_METHODS:
            for classification in CLASSIFICATIONS:
                result = class_revenue_responsibility(det, method, classification)
                self.assertTrue(math.isclose(sum(result["class_totals"].values()), total, abs_tol=1e-3))
                for pool, alloc in result["allocations"].items():
                    self.assertTrue(math.isclose(sum(alloc.values()), result["pools"][pool], abs_tol=1e-6))
                self.assertNotIn("large_power", result["allocations"]["secondary_demand"])
                self.assertNotIn("large_power", result["allocations"]["secondary_customer"])

    def test_allocate_with_factors_validation(self):
        self.assertEqual(allocate_with_factors({"x": 10}, {"x": {"a": 0.5, "b": 0.5}}), {"x": {"a": 5, "b": 5}})
        with self.assertRaises(ValueError):
            allocate_with_factors({"x": 10}, {"x": {"a": 0.5, "b": 0.4}})
        with self.assertRaises(ValueError):
            allocate_with_factors({"x": 10}, {"y": {"a": 1.0}})

    def test_weighted_customers(self):
        shares = weighted_customer_allocator({"a": 100, "b": 10}, {"a": 1, "b": 10})
        self.assertAlmostEqual(shares["a"], 0.5)
        with self.assertRaises(ValueError):
            weighted_customer_allocator({"a": 1}, {"b": 1})


if __name__ == "__main__":
    unittest.main()
