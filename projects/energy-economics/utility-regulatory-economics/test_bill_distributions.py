import statistics
import unittest

from bill_distributions import (annual_bill, bill_change_distribution, breakeven_kwh, calibrate_energy_rate,
                                percentile, sample_customers)

SAMPLE = dict(n=2_000, seed=11, median_kwh=8_600, sigma=0.55, load_factor_low=0.25, load_factor_high=0.55)


class SampleTests(unittest.TestCase):
    def test_seed_reproducibility(self):
        self.assertEqual(sample_customers(**SAMPLE), sample_customers(**SAMPLE))
        other = dict(SAMPLE, seed=12)
        self.assertNotEqual(sample_customers(**SAMPLE), sample_customers(**other))

    def test_demand_consistent_with_load_factor(self):
        for c in sample_customers(**SAMPLE):
            lf = c["annual_kwh"] / 8760 / c["billing_kw"]
            self.assertGreaterEqual(lf, 0.25 - 1e-12)
            self.assertLessEqual(lf, 0.55 + 1e-12)

    def test_invalid(self):
        for bad in (dict(SAMPLE, n=0), dict(SAMPLE, median_kwh=0), dict(SAMPLE, load_factor_low=0.6)):
            with self.assertRaises(ValueError):
                sample_customers(**bad)


class TariffTests(unittest.TestCase):
    def setUp(self):
        self.customers = sample_customers(**SAMPLE)
        self.target = 446.0 * len(self.customers)

    def test_calibration_is_revenue_neutral(self):
        for fixed, demand in [(12, 0), (25, 0), (12, 4)]:
            t = calibrate_energy_rate(self.customers, self.target, fixed, demand)
            self.assertAlmostEqual(sum(annual_bill(c, t) for c in self.customers), self.target, places=4)
        with self.assertRaises(ValueError):
            calibrate_energy_rate(self.customers, 1.0, 25)

    def test_bill_by_hand(self):
        t = {"fixed_per_month": 10, "energy_per_kwh": 0.05, "demand_per_kw_month": 2}
        self.assertAlmostEqual(annual_bill({"annual_kwh": 1_000, "billing_kw": 3}, t), 120 + 50 + 72)

    def test_percentile_matches_statistics(self):
        values = [c["annual_kwh"] for c in self.customers[:301]]
        cuts = statistics.quantiles(values, n=100, method="inclusive")
        for k, cut in enumerate(cuts, 1):
            self.assertAlmostEqual(percentile(values, k), cut, places=8)
        self.assertEqual(percentile([3.0], 50), 3.0)
        self.assertEqual(percentile([1.0, 2.0], 0), 1.0)
        self.assertEqual(percentile([1.0, 2.0], 100), 2.0)

    def test_revenue_neutral_fixed_increase_breaks_even_at_mean_usage(self):
        old = calibrate_energy_rate(self.customers, self.target, 12)
        new = calibrate_energy_rate(self.customers, self.target, 25)
        mean_kwh = statistics.fmean(c["annual_kwh"] for c in self.customers)
        self.assertAlmostEqual(breakeven_kwh(old, new), mean_kwh, places=6)
        dist = bill_change_distribution(self.customers, old, new)
        below_mean = sum(c["annual_kwh"] < mean_kwh for c in self.customers) / len(self.customers)
        self.assertAlmostEqual(dist["share_rising"], below_mean)
        self.assertGreater(dist["share_rising"], 0.5)  # right-skewed usage: median below mean
        self.assertAlmostEqual(dist["mean_change"], 0.0, places=8)

    def test_share_rising_brute_force(self):
        old = calibrate_energy_rate(self.customers, self.target, 12)
        new = calibrate_energy_rate(self.customers, self.target, 12, 4)
        dist = bill_change_distribution(self.customers, old, new)
        rising = [annual_bill(c, new) > annual_bill(c, old) for c in self.customers]
        self.assertAlmostEqual(dist["share_rising"], sum(rising) / len(rising))
        over = [100 * (annual_bill(c, new) / annual_bill(c, old) - 1) > 10 for c in self.customers]
        self.assertAlmostEqual(dist["share_rising_over_threshold"], sum(over) / len(over))
        self.assertIsNone(breakeven_kwh(old, new))

    def test_uniform_increase(self):
        old = calibrate_energy_rate(self.customers, self.target, 12)
        new = calibrate_energy_rate(self.customers, self.target * 1.05, 12)
        dist = bill_change_distribution(self.customers, old, new)
        self.assertEqual(dist["share_rising"], 1.0)
        self.assertEqual(dist["share_rising_by_usage_quintile"], [1.0] * 5)
        self.assertIsNone(breakeven_kwh(old, new))

    def test_invalid_tariff(self):
        with self.assertRaises(ValueError):
            annual_bill({"annual_kwh": 1, "billing_kw": 1}, {"fixed_per_month": 1})
        with self.assertRaises(ValueError):
            percentile([], 50)


if __name__ == "__main__":
    unittest.main()
