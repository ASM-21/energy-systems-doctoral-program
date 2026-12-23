import itertools
import math
import unittest

import resource_adequacy as ra
from resource_adequacy import AvailableCapacity, DemandCurve, Unit


HAND = [Unit("A", 100, 0.05), Unit("B", 100, 0.05), Unit("C", 50, 0.10)]


def brute_force(units, load):
    """Enumerate every outage state: P(available < load) and E[shortfall]."""
    p_short = 0.0
    shortfall = 0.0
    for states in itertools.product((0, 1), repeat=len(units)):
        p = 1.0
        avail = 0
        for u, down in zip(units, states):
            p *= u.forced_outage_rate if down else 1.0 - u.forced_outage_rate
            avail += 0 if down else u.capacity_mw
        if avail < load:
            p_short += p
            shortfall += p * (load - avail)
    return p_short, shortfall


class OutageTableTests(unittest.TestCase):
    def test_hand_example_table(self):
        table = ra.capacity_outage_table(HAND)
        expected = {0: 0.81225, 50: 0.09025, 100: 0.0855, 150: 0.0095, 200: 0.00225, 250: 0.00025}
        for k, p in expected.items():
            self.assertAlmostEqual(table[k], p, places=12)
        self.assertAlmostEqual(sum(table), 1.0, places=12)
        self.assertEqual(sum(1 for p in table if p > 0), 6)

    def test_hand_example_metrics(self):
        h = ra.hand_example()
        self.assertEqual([round(x["lolp"], 5) for x in h["hours"]], [0.012, 0.0975, 0.18775, 0.18775])
        self.assertEqual(
            [round(x["expected_unserved_mwh"], 4) for x in h["hours"]], [0.6175, 3.6625, 7.49, 13.1225]
        )
        self.assertAlmostEqual(h["lolh_hours"], 0.485, places=10)
        self.assertAlmostEqual(h["eue_mwh"], 24.8925, places=10)
        self.assertAlmostEqual(h["ucap_mw"], 235.0)

    def test_splitting_a_unit_trades_frequency_for_depth(self):
        split = [Unit("G1", 100, 0.05), Unit("G2", 100, 0.05), Unit("G3a", 25, 0.10), Unit("G3b", 25, 0.10)]
        cap = AvailableCapacity.from_units(split)
        self.assertAlmostEqual(cap.prob_short(140), 0.02055, places=12)
        self.assertAlmostEqual(cap.expected_shortfall(140), 0.532, places=12)

    def test_matches_enumeration(self):
        units = [Unit("a", 30, 0.08), Unit("b", 50, 0.03), Unit("c", 20, 0.2), Unit("d", 50, 0.1)]
        cap = AvailableCapacity.from_units(units)
        for load in (0, 15, 49.5, 80, 100, 120.3, 149.99, 150, 151):
            p, e = brute_force(units, load)
            self.assertAlmostEqual(cap.prob_short(load), p, places=12)
            self.assertAlmostEqual(cap.expected_shortfall(load), e, places=9)

    def test_mean_available_equals_ucap(self):
        fleet = ra.default_fleet()
        cap = AvailableCapacity.from_units(fleet)
        self.assertAlmostEqual(cap.mean_available(), ra.ucap_mw(fleet), places=8)

    def test_invalid_units(self):
        with self.assertRaises(ValueError):
            ra.capacity_outage_table([Unit("x", 0, 0.1)])
        with self.assertRaises(ValueError):
            ra.capacity_outage_table([Unit("x", 10, 1.0)])
        with self.assertRaises(ValueError):
            ra.capacity_outage_table([Unit("x", 10.5, 0.1)])


class ProfileTests(unittest.TestCase):
    def test_profiles_shape(self):
        load = ra.synthetic_load_profile(1000.0)
        solar = ra.synthetic_solar_profile(100.0)
        self.assertEqual(len(load), 8760)
        self.assertEqual(len(solar), 8760)
        self.assertAlmostEqual(max(load), 1000.0, places=9)
        self.assertTrue(all(s >= 0 for s in solar))
        self.assertTrue(all(solar[d * 24 + h] == 0 for d in range(365) for h in (0, 1, 2, 3, 23)))
        peak_hour = max(range(8760), key=load.__getitem__) % 24
        self.assertEqual(peak_hour, 17)


class ReliabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fleet = ra.default_fleet()
        cls.cap = AvailableCapacity.from_units(cls.fleet)
        cls.load = ra.synthetic_load_profile()

    def test_metrics_monotone_in_added_capacity(self):
        values = [ra.reliability_metrics(self.cap, self.load, added_perfect_mw=k) for k in (-50, 0, 50, 100)]
        for a, b in zip(values, values[1:]):
            for key in a:
                self.assertGreater(a[key], b[key])

    def test_lole_days_not_more_than_lolh_hours_and_days(self):
        m = ra.reliability_metrics(self.cap, self.load)
        self.assertLessEqual(m["lole_days_per_year"], m["lolh_hours_per_year"])
        self.assertLessEqual(m["lole_days_per_year"], 365)

    def test_target_hit(self):
        k = ra.perfect_capacity_for_target(self.cap, self.load, 0.1)
        m = ra.reliability_metrics(self.cap, self.load, added_perfect_mw=k)
        # Available capacity is integer MW, so day-based LOLE moves in small
        # jumps; the bisection lands on the jump that crosses the target.
        self.assertLessEqual(m["lole_days_per_year"], 0.1)
        self.assertGreater(m["lole_days_per_year"], 0.095)
        below = ra.reliability_metrics(self.cap, self.load, added_perfect_mw=k - 0.01)
        self.assertGreater(below["lole_days_per_year"], 0.1)
        self.assertGreater(k, 0)

    def test_perfect_resource_elcc_equals_its_size(self):
        flat = [40.0] * 8760
        self.assertAlmostEqual(ra.elcc_mw(self.cap, self.load, flat), 40.0, places=2)
        self.assertAlmostEqual(
            ra.elcc_mw(self.cap, self.load, flat, metric="lole_days_per_year"), 40.0, delta=0.02
        )

    def test_lumpy_unit_accredits_below_ucap(self):
        big = ra.added_units_elcc_mw(self.fleet, self.load, [Unit("n", 150, 0.06)])
        small = ra.added_units_elcc_mw(self.fleet, self.load, [Unit(f"n{i}", 30, 0.06) for i in range(5)])
        self.assertLess(big, small)
        self.assertLess(small, 150 * 0.94)
        self.assertGreater(big, 0)

    def test_solar_marginal_elcc_declines_under_eue(self):
        rows = ra.solar_elcc_tranches(self.cap, self.load, 100.0, 4)
        marg = [r["marginal_elcc_mw"] for r in rows]
        self.assertTrue(all(a > b for a, b in zip(marg, marg[1:])))
        self.assertTrue(all(0 < m < 100 for m in marg))
        for r in rows:
            self.assertGreaterEqual(r["average_elcc_pct"] + 1e-9, r["marginal_elcc_pct"])

    def test_economic_optimum_first_order_condition(self):
        cone, voll = 120_000.0, 10_000.0
        opt = ra.optimal_perfect_capacity(self.cap, self.load, cone, voll)
        # LOLH moves in small steps (integer-MW capacity), so allow 0.02 h.
        self.assertAlmostEqual(opt["lolh_hours_per_year"], cone / voll, delta=0.02)
        k = opt["added_perfect_mw"]
        here = ra.total_cost(self.cap, self.load, k, cone, voll)
        for d in (-10.0, 10.0):
            self.assertGreater(ra.total_cost(self.cap, self.load, k + d, cone, voll), here)

    def test_eue_derivative_is_minus_lolh(self):
        k, h = 20.0, 0.5
        up = ra.reliability_metrics(self.cap, self.load, added_perfect_mw=k + h)["eue_mwh_per_year"]
        dn = ra.reliability_metrics(self.cap, self.load, added_perfect_mw=k - h)["eue_mwh_per_year"]
        lolh = ra.reliability_metrics(self.cap, self.load, added_perfect_mw=k)["lolh_hours_per_year"]
        self.assertAlmostEqual((up - dn) / (2 * h), -lolh, delta=0.02 * lolh)


class EconomicsTests(unittest.TestCase):
    def test_scarcity_hours_and_voll(self):
        self.assertAlmostEqual(ra.scarcity_hours_for_cost_recovery(120_000, 10_000, 80), 120_000 / 9_920)
        self.assertAlmostEqual(ra.implied_voll(120_000, 0.25), 480_000)
        with self.assertRaises(ValueError):
            ra.scarcity_hours_for_cost_recovery(1, 50, 80)
        with self.assertRaises(ValueError):
            ra.implied_voll(1, 0)

    def test_demand_curve(self):
        c = DemandCurve()
        self.assertAlmostEqual(c.price(900, 1000, 200), 300)
        self.assertAlmostEqual(c.price(975, 1000, 200), 250)
        self.assertAlmostEqual(c.price(1000, 1000, 200), 200)
        self.assertAlmostEqual(c.price(1025, 1000, 200), 100)
        self.assertAlmostEqual(c.price(1100, 1000, 200), 0)

    def test_auction_partial_clear_on_step(self):
        offers = [("a", 900.0, 10.0), ("b", 200.0, 150.0)]
        r = ra.clear_capacity_auction(offers, 1000.0, 200.0)
        self.assertAlmostEqual(r["price_per_mw_day"], 150.0)
        self.assertAlmostEqual(r["cleared_mw"], 1012.5, places=3)
        self.assertAlmostEqual(r["cleared_by_offer"]["b"], 112.5, places=3)

    def test_auction_clears_on_demand_curve_when_supply_runs_out(self):
        r = ra.clear_capacity_auction([("a", 970.0, 10.0)], 1000.0, 200.0)
        self.assertAlmostEqual(r["price_per_mw_day"], 260.0)
        self.assertAlmostEqual(r["cleared_mw"], 970.0)

    def test_auction_accumulates_repeated_offer_names(self):
        r = ra.clear_capacity_auction([("g", 10.0, 10.0), ("g", 10.0, 20.0)], 1000.0, 200.0)
        self.assertAlmostEqual(r["cleared_mw"], 20.0)
        self.assertAlmostEqual(r["cleared_by_offer"]["g"], 20.0)

    def test_bisect_returns_satisfying_side_of_a_step(self):
        cap = AvailableCapacity.from_units([Unit("u", 1, 0.10)])
        load = [1.123987] + [0.0] * 23
        k = ra.perfect_capacity_for_target(cap, load, 0.5)
        self.assertLessEqual(ra.reliability_metrics(cap, load, added_perfect_mw=k)["lole_days_per_year"], 0.5)

    def test_auction_offer_above_curve_not_cleared(self):
        r = ra.clear_capacity_auction([("a", 1000.0, 10.0), ("b", 50.0, 250.0)], 1000.0, 200.0)
        self.assertEqual(r["cleared_by_offer"]["b"], 0.0)
        self.assertAlmostEqual(r["price_per_mw_day"], 200.0)


class DefaultCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = ra._round(ra.default_case())

    def test_published_numbers(self):
        r = self.r
        self.assertEqual(r["fleet"]["installed_mw"], 1250)
        self.assertAlmostEqual(r["fleet"]["ucap_mw"], 1175.8)
        self.assertAlmostEqual(r["base"]["lole_days_per_year"], 0.478, places=3)
        self.assertAlmostEqual(r["base"]["lolh_hours_per_year"], 1.319, places=3)
        self.assertAlmostEqual(r["target_0p1_days"]["added_perfect_mw"], 78.0, delta=0.05)
        self.assertAlmostEqual(r["economic_optimum"]["added_perfect_mw"], -118.3, delta=0.1)
        self.assertAlmostEqual(r["implied_voll_at_target"] / 1000, 478.2, delta=0.5)
        self.assertAlmostEqual(r["accreditation"]["one_150_elcc_mw"], 113.7, delta=0.05)
        self.assertAlmostEqual(r["accreditation"]["five_30_elcc_mw"], 138.1, delta=0.05)
        marg = [row["marginal_elcc_mw"] for row in r["solar_tranches_eue"]]
        self.assertEqual([round(m, 1) for m in marg], [29.4, 22.7, 17.1, 12.8, 9.5])
        cum = r["solar_tranches_eue"][-1]["cumulative_elcc_mw"]
        self.assertAlmostEqual(sum(marg), cum, places=5)
        self.assertAlmostEqual(cum, 91.5, delta=0.05)

    def test_auction_cases(self):
        a = self.r["auction"]
        self.assertAlmostEqual(a["long_run_with_entry"]["price_per_mw_day"], 219.178, places=3)
        self.assertAlmostEqual(a["long_run_with_entry"]["cleared_mw"], a["requirement_ucap_mw"], places=2)
        self.assertAlmostEqual(a["short_run_no_entry_no_dr"]["price_per_mw_day"], 328.767, places=3)
        self.assertAlmostEqual(a["short_run_no_entry_with_dr"]["price_per_mw_day"], 303.1, delta=0.05)


if __name__ == "__main__":
    unittest.main()
