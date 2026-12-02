"""Tests for the market-design sequence.

Most expected values below are worked by hand from the synthetic data so a
reader can check them on paper; the rest are identities (duality, revenue
reconciliation) that must hold for any data.
"""
import math
import tempfile
import unittest
from pathlib import Path

import numpy as np

import market_design as md
import run

HERE = Path(__file__).resolve().parent
PARAMS = md.load_parameters()

# Two toy units for hand checks: cheap/dirty and expensive/clean.
TOY = [
    {"name": "coal", "zone": "system", "marginal_cost": 20.0, "capacity": 100.0, "emissions_rate": 1.0,
     "fixed_cost": 0.0},
    {"name": "gas", "zone": "system", "marginal_cost": 50.0, "capacity": 100.0, "emissions_rate": 0.4,
     "fixed_cost": 0.0},
]


class Step0Benchmark(unittest.TestCase):
    """The merit-order-dispatch lab stays the verified benchmark."""

    @classmethod
    def setUpClass(cls):
        cls.lab = run.load_merit_order_lab()
        cls.units = run.baseline_units(cls.lab)
        cls.rows = run.step0(cls.units, cls.lab)

    def test_all_benchmark_cases_reproduced(self):
        self.assertEqual(len(self.rows), len(run.BASELINE_CASES))
        for r in self.rows:
            with self.subTest(case=r["case"]):
                self.assertAlmostEqual(r["price_merit_order_lab"], r["price_this_lab"], places=6)
                self.assertAlmostEqual(r["objective_merit_order_lab"], r["objective_this_lab"], places=4)
                self.assertAlmostEqual(r["emissions_merit_order_lab"], r["emissions_this_lab"], places=6)
                self.assertAlmostEqual(r["dr_mw_merit_order_lab"], r["dr_mw_this_lab"], places=6)
                self.assertLess(r["max_abs_dispatch_diff_mw"], 1e-6)

    def test_hand_checked_baseline(self):
        # 1000 MW: A 500 @ 20 and B 400 @ 35 full, C 100 of 300 @ 60 sets the price.
        r = md.baseline_single_hour(self.units, 1000.0)
        self.assertAlmostEqual(r["price"], 60.0, places=6)
        np.testing.assert_allclose(r["generation_mw"], [500.0, 400.0, 100.0], atol=1e-6)
        self.assertAlmostEqual(r["fuel_cost_usd"], 500 * 20 + 400 * 35 + 100 * 60, places=4)
        self.assertAlmostEqual(r["emissions_tco2"], 500 * 0.9 + 400 * 0.55 + 100 * 0.1, places=6)

    def test_infeasible_demand_rejected(self):
        with self.assertRaises(ValueError):
            md.baseline_single_hour(self.units, 1300.0)
        with self.assertRaises(ValueError):
            md.baseline_single_hour(self.units, 100.0, dr_max_mw=200.0)


class ClearingAndDuals(unittest.TestCase):
    def test_toy_price_and_dispatch(self):
        r = md.clear_market(TOY, [150.0])
        self.assertAlmostEqual(r["lmp"]["system"][0], 50.0, places=6)
        np.testing.assert_allclose(r["generation_mw"][:, 0], [100.0, 50.0], atol=1e-6)

    def test_shed_sets_price_when_short(self):
        r = md.clear_market(TOY, [230.0], shed_price=900.0)
        self.assertAlmostEqual(r["shed_mw"]["system"][0], 30.0, places=6)
        self.assertAlmostEqual(r["lmp"]["system"][0], 900.0, places=6)

    def test_lmp_equals_finite_difference_single_hour(self):
        r = md.clear_market(TOY, [150.0], carbon_price=30.0)
        fd = md.finite_difference_price(TOY, [150.0], 0, carbon_price=30.0)
        self.assertAlmostEqual(r["lmp"]["system"][0], fd, places=5)
        # gas is marginal: 50 + 30 * 0.4
        self.assertAlmostEqual(fd, 62.0, places=5)

    def test_lmp_equals_finite_difference_under_ordc(self):
        fleet = md.load_fleet()
        load = md.load_day_types()["peak"]["load_mw"]
        segs = md.design_reserve_curve("ordc", PARAMS)[0]
        r = md.clear_market(fleet, load, shed_price=PARAMS["voll_usd_per_mwh"], reserve_segments=segs)
        for hour in (3, 14, 16):  # off-peak, scarcity, deepest scarcity
            fd = md.finite_difference_price(fleet, load, hour, shed_price=PARAMS["voll_usd_per_mwh"],
                                            reserve_segments=segs)
            self.assertAlmostEqual(r["lmp"]["system"][hour], fd, places=4)

    def test_lmp_equals_finite_difference_with_storage(self):
        fleet = md.load_fleet()
        load = md.load_day_types()["shoulder"]["load_mw"]
        sto = {"power_mw": 100.0, "energy_mwh": 400.0, "eta_charge": 0.92, "eta_discharge": 0.92}
        r = md.clear_market(fleet, load, storage=sto)
        for hour in (4, 16):
            fd = md.finite_difference_price(fleet, load, hour, storage=sto)
            self.assertAlmostEqual(r["lmp"]["system"][hour], fd, places=4)

    def test_validation(self):
        with self.assertRaises(ValueError):
            md.clear_market(TOY, [-1.0])
        with self.assertRaises(ValueError):
            md.clear_market(TOY, [10.0], carbon_price=-1.0)
        with self.assertRaises(ValueError):
            md.clear_market(TOY, [10.0], line_limit_mw=10.0)  # one-zone fleet
        with self.assertRaises(ValueError):
            md.clear_market(TOY, [10.0], storage={"power_mw": 1, "energy_mwh": 1,
                                                  "eta_charge": 1.2, "eta_discharge": 0.9})
        bad = [{"name": "x", "zone": "system", "marginal_cost": -1, "capacity": 1,
                "emissions_rate": 0, "fixed_cost": 0}]
        with self.assertRaises(ValueError):
            md.clear_market(bad, [0.5])

    def test_reserve_valued_above_shed_price_is_rejected(self):
        # A reserve block worth 980 with shed at 1000 and gas at 50: shedding 1 MW
        # of load to hold 1 MW of reserve would gain 980 - 1000 + 50 > 0.
        segs = [{"mw": 10.0, "value": 980.0}]
        with self.assertRaises(ValueError):
            md.clear_market(TOY, [150.0], shed_price=1000.0, reserve_segments=segs)


class Step1Carbon(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.units = run.baseline_units()

    def test_switching_prices_by_hand(self):
        taus = {(s["dirtier"], s["cleaner"]): s["tau_usd_per_tco2"] for s in md.switching_prices(self.units)}
        self.assertAlmostEqual(taus[("Unit_A", "Unit_B")], 15 / 0.35, places=9)  # 42.857
        self.assertAlmostEqual(taus[("Unit_A", "Unit_C")], 40 / 0.80, places=9)  # 50
        self.assertAlmostEqual(taus[("Unit_B", "Unit_C")], 25 / 0.45, places=9)  # 55.556

    def test_pass_through_equals_marginal_emissions_rate(self):
        rows = {r["carbon_price"]: r for r in md.carbon_sweep(self.units, 1000.0, [25.0, 100.0])}
        self.assertAlmostEqual(rows[25.0]["pass_through"], 0.10, places=6)   # C marginal
        self.assertAlmostEqual(rows[100.0]["pass_through"], 0.90, places=6)  # A marginal
        self.assertAlmostEqual(rows[25.0]["price"], 60 + 25 * 0.10, places=6)
        self.assertAlmostEqual(rows[100.0]["price"], 20 + 100 * 0.90, places=6)

    def test_emissions_fall_after_switch(self):
        rows = {r["carbon_price"]: r for r in md.carbon_sweep(self.units, 1000.0, [0.0, 100.0])}
        self.assertAlmostEqual(rows[0.0]["emissions_tco2"], 680.0, places=6)
        # C 300, B 400, A 300 = 30 + 220 + 270
        self.assertAlmostEqual(rows[100.0]["emissions_tco2"], 520.0, places=6)

    def test_rents_reconcile_to_revenue(self):
        for r in md.carbon_sweep(self.units, 1000.0, [0.0, 40.0, 100.0]):
            costs = sum((u["marginal_cost"] + r["carbon_price"] * u["emissions_rate"]) * g
                        for u, g in zip(self.units, r["generation_mw"]))
            self.assertAlmostEqual(sum(r["inframarginal_rent_usd"]) + costs,
                                   r["consumer_energy_payment_usd"], places=4)

    def test_dispatch_change_detection_skips_ties(self):
        sweep = md.carbon_sweep(self.units, 1000.0, np.arange(0, 151, 5, dtype=float))
        self.assertEqual(run.dispatch_changes(sweep), [50.0])


class Step2DemandResponse(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.units = run.baseline_units()
        cls.bids = md.load_demand_bids()
        cls.cases = md.dr_compensation_cases(cls.units, 900.0, cls.bids, 45.0, 5000.0)

    def test_no_response_sheds_at_voll(self):
        c = self.cases["no_response"]
        self.assertAlmostEqual(c["shed_mw"], 100.0, places=6)  # 1300 MW against 1200 MW of supply
        self.assertAlmostEqual(c["price"], 5000.0, places=6)

    def test_efficient_bids_clear_at_unit_c(self):
        c = self.cases["efficient"]
        self.assertAlmostEqual(c["price"], 60.0, places=6)
        np.testing.assert_allclose(c["flex_served_mw"], [100, 100, 0, 0], atol=1e-6)
        self.assertAlmostEqual(c["reduction_mw"], 200.0, places=6)

    def test_full_lmp_over_reduces_by_hand(self):
        # Block 2 (value 90) acts as a bid of 90 - 45 = 45 < 60 and drops out.
        c = self.cases["full_lmp"]
        np.testing.assert_allclose(c["flex_served_mw"], [100, 0, 0, 0], atol=1e-6)
        self.assertAlmostEqual(c["welfare_loss_vs_efficient_usd"], (90 - 60) * 100, places=4)
        self.assertAlmostEqual(c["dr_payment_usd"], 60 * 300, places=4)

    def test_net_lmp_restores_efficiency(self):
        c, e = self.cases["net_lmp"], self.cases["efficient"]
        np.testing.assert_allclose(c["flex_served_mw"], e["flex_served_mw"], atol=1e-6)
        self.assertAlmostEqual(c["welfare_loss_vs_efficient_usd"], 0.0, places=6)
        self.assertAlmostEqual(c["dr_payment_usd"], (60 - 45) * 200, places=4)

    def test_zero_retail_rate_makes_full_and_net_identical(self):
        cases = md.dr_compensation_cases(self.units, 900.0, self.bids, 0.0, 5000.0)
        self.assertAlmostEqual(cases["full_lmp"]["welfare_loss_vs_efficient_usd"], 0.0, places=6)
        self.assertAlmostEqual(cases["full_lmp"]["dr_payment_usd"], cases["net_lmp"]["dr_payment_usd"], places=6)

    def test_net_payment_never_negative_and_ties_flagged(self):
        high = md.dr_compensation_cases(self.units, 900.0, self.bids, 80.0, 5000.0)
        self.assertGreaterEqual(high["net_lmp"]["dr_payment_usd"], 0.0)
        tie = md.dr_compensation_cases(self.units, 900.0, self.bids, 30.0, 5000.0)  # 90 - 30 = 60
        self.assertTrue(tie["full_lmp"]["degenerate"])
        self.assertFalse(self.cases["full_lmp"]["degenerate"])


class Step3Scarcity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fleet = md.load_fleet()
        cls.days = md.load_day_types()
        cls.revs = {d: md.annual_revenue(cls.fleet, cls.days, d, PARAMS) for d in md.DESIGNS}

    def test_ordc_first_block_by_hand(self):
        segs = md.ordc_segments(5000.0, 30.0, 25.0, 25.0, 300.0, reference_energy_price=120.0)
        lolp = 0.5 * math.erfc((12.5 - 30.0) / (25.0 * math.sqrt(2.0)))  # P(Z > -0.7)
        self.assertAlmostEqual(segs[0]["lolp"], lolp, places=12)
        self.assertAlmostEqual(segs[0]["value"], 4880.0 * lolp, places=9)
        self.assertEqual(len(segs), 12)
        values = [s["value"] for s in segs]
        self.assertEqual(values, sorted(values, reverse=True))

    def test_ordc_parameter_validation(self):
        with self.assertRaises(ValueError):
            md.ordc_segments(5000.0, 30.0, 0.0, 25.0, 300.0)
        with self.assertRaises(ValueError):
            md.ordc_segments(5000.0, 30.0, 25.0, 25.0, 300.0, reference_energy_price=5000.0)

    def test_energy_reserve_kkt_identity(self):
        # A unit selling both energy and reserve has no reserve offer cost, so it must
        # be indifferent between the two: LMP - energy offer = reserve price.
        segs = md.design_reserve_curve("ordc", PARAMS)[0]
        r = md.clear_market(self.fleet, self.days["peak"]["load_mw"], shed_price=PARAMS["voll_usd_per_mwh"],
                            reserve_segments=segs)
        checked = 0
        for i, u in enumerate(self.fleet):
            for t in range(r["hours"]):
                p, q = r["generation_mw"][i, t], r["reserve_mw"][i, t]
                if p > 1e-6 and q > 1e-6:
                    self.assertAlmostEqual(r["lmp"]["system"][t] - u["marginal_cost"],
                                           r["reserve_price"][t], places=5)
                    checked += 1
        self.assertGreater(checked, 0)
        self.assertLessEqual(r["lmp"]["system"].max(), PARAMS["voll_usd_per_mwh"])

    def test_reserve_price_is_the_marginal_ordc_block(self):
        segs = md.design_reserve_curve("ordc", PARAMS)[0]
        load = self.days["peak"]["load_mw"]
        r = md.clear_market(self.fleet, load, shed_price=PARAMS["voll_usd_per_mwh"], reserve_segments=segs)
        t = int(np.argmax(load))  # 1383 MW: 17 MW of headroom, inside the first 25 MW block
        self.assertAlmostEqual(r["reserve_held_mw"][t], 1400.0 - 1383.0, places=6)
        self.assertAlmostEqual(r["reserve_price"][t], segs[0]["value"], places=6)
        self.assertAlmostEqual(r["lmp"]["system"][t], 120.0 + segs[0]["value"], places=5)

    def test_fixed_requirement_prices_at_penalty_when_short(self):
        segs = md.fixed_requirement_segments(100.0, 850.0)
        r = md.clear_market(self.fleet, [1350.0], shed_price=5000.0, reserve_segments=segs)
        self.assertAlmostEqual(r["reserve_price"][0], 850.0, places=6)
        self.assertAlmostEqual(r["lmp"]["system"][0], 120.0 + 850.0, places=6)
        r = md.clear_market(self.fleet, [1200.0], shed_price=5000.0, reserve_segments=segs)
        self.assertAlmostEqual(r["reserve_price"][0], 0.0, places=6)

    def test_energy_only_peaker_earns_nothing_without_shortage(self):
        # Peak load 1383 MW < 1400 MW of capacity, so the price never exceeds 120.
        for d in ("energy_only_capped", "energy_only_voll"):
            i = self.revs[d]["units"].index("Unit_D")
            self.assertAlmostEqual(self.revs[d]["net_revenue_per_mw_yr"][i], 0.0, places=4)
            self.assertAlmostEqual(self.revs[d]["missing_money_per_mw_yr"][i], 80000.0, places=4)

    def test_fixed_requirement_peaker_revenue_by_hand(self):
        # Under the fixed requirement the reserve is short whenever load > 1300 MW;
        # each such hour pays every MW of capacity 850. Peak day: hours 13 to 19
        # (1304, 1347, 1374, 1383, 1374, 1347, 1304), 7 hours x 8 days = 56 hours.
        i = self.revs["fixed_reserve_penalty"]["units"].index("Unit_D")
        self.assertAlmostEqual(self.revs["fixed_reserve_penalty"]["net_revenue_per_mw_yr"][i],
                               56 * 850.0, places=3)
        self.assertEqual(self.revs["fixed_reserve_penalty"]["totals"]["scarcity_hours"], 56.0)

    def test_missing_money_ordering(self):
        mm = {d: self.revs[d]["missing_money_per_mw_yr"][3] for d in md.DESIGNS}
        self.assertGreater(mm["energy_only_voll"], mm["fixed_reserve_penalty"])
        self.assertGreater(mm["fixed_reserve_penalty"], mm["ordc"])

    def test_revenue_equivalence_across_designs(self):
        # With no shedding, a capacity price set to the peaker's gap and paid to every
        # MW, consumers pay the same total under every design (to rounding).
        cap = sum(u["capacity"] for u in self.fleet)
        totals = []
        for d, rv in self.revs.items():
            t = rv["totals"]
            totals.append(t["consumer_energy_usd"] + t["consumer_reserve_usd"]
                          + md.capacity_price_to_retain(rv, "Unit_D") * cap)
            self.assertEqual(t["shed_mwh"], 0.0)
        self.assertLess(max(totals) - min(totals), 1.0)  # USD per year, on about 557 MUSD
        # Dispatch, and so production cost, is identical: the designs only move money.
        costs = [rv["totals"]["production_cost_usd"] for rv in self.revs.values()]
        self.assertLess(max(costs) - min(costs), 1e-3)

    def test_revenue_reconciles(self):
        # Consumer energy + reserve payments = production cost + all units' operating margins.
        for d, rv in self.revs.items():
            t = rv["totals"]
            margins = sum((rv["energy_margin_per_mw_yr"][i] + rv["reserve_revenue_per_mw_yr"][i]) * u["capacity"]
                          for i, u in enumerate(self.fleet))
            self.assertAlmostEqual(t["consumer_energy_usd"] + t["consumer_reserve_usd"],
                                   t["production_cost_usd"] + margins, delta=1e-3)

    def test_revenue_reconciles_with_storage(self):
        sto = {"power_mw": 100.0, "energy_mwh": 400.0, "eta_charge": 0.92, "eta_discharge": 0.92}
        rv = md.annual_revenue(self.fleet, self.days, "ordc", PARAMS, storage=sto)
        t = rv["totals"]
        margins = sum((rv["energy_margin_per_mw_yr"][i] + rv["reserve_revenue_per_mw_yr"][i]) * u["capacity"]
                      for i, u in enumerate(self.fleet))
        self.assertAlmostEqual(t["consumer_energy_usd"] + t["consumer_reserve_usd"],
                               t["production_cost_usd"] + margins + t["storage_net_revenue_usd"], delta=1e-3)
        self.assertGreater(t["storage_net_revenue_usd"], 0.0)

    def test_shortage_raises_energy_only_revenue(self):
        rv = md.annual_revenue(self.fleet, self.days, "energy_only_voll", PARAMS, load_scale={"peak": 1.04})
        self.assertGreater(rv["totals"]["shed_mwh"], 0.0)
        self.assertAlmostEqual(rv["totals"]["max_price"], PARAMS["voll_usd_per_mwh"], places=6)
        capped = md.annual_revenue(self.fleet, self.days, "energy_only_capped", PARAMS, load_scale={"peak": 1.04})
        self.assertAlmostEqual(capped["totals"]["max_price"], PARAMS["energy_only_offer_cap_usd_per_mwh"], places=6)
        self.assertLess(capped["net_revenue_per_mw_yr"][3], rv["net_revenue_per_mw_yr"][3])

    def test_unknown_design_rejected(self):
        with self.assertRaises(ValueError):
            md.design_reserve_curve("capacity_auction", PARAMS)


class Step4Storage(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fleet = md.load_fleet()
        cls.days = md.load_day_types()
        cls.solver = staticmethod(run.storage_lab_solver())
        cls.peak = md.storage_price_effect(cls.fleet, cls.days["peak"]["load_mw"], PARAMS,
                                           price_taker_solver=cls.solver)

    def test_storage_lab_and_fallback_agree(self):
        prices = list(self.peak["prices_without_storage"])
        args = (prices, 400.0, 100.0, 0.92, 0.92)
        c1, d1 = self.solver(*args)
        c2, d2 = md._price_taker_schedule(*args)
        p = np.asarray(prices)
        self.assertAlmostEqual(float(p @ (np.asarray(d1) - c1)), float(p @ (d2 - c2)), places=3)

    def test_price_taker_estimate_overstates(self):
        self.assertGreater(self.peak["estimate_usd"], self.peak["executed_usd"])
        self.assertGreater(self.peak["estimate_usd"], 10 * self.peak["cleared_usd"])

    def test_cleared_storage_is_feasible(self):
        ch, dis = self.peak["cleared_charge"], self.peak["cleared_discharge"]
        self.assertTrue(np.all(ch >= -1e-9) and np.all(ch <= 100 + 1e-6))
        self.assertTrue(np.all(dis >= -1e-9) and np.all(dis <= 100 + 1e-6))
        self.assertLess(float(np.max(ch * dis)), 1e-6)  # no simultaneous charge and discharge
        # Energy balance over the day: charged energy x eta_c = discharged energy / eta_d.
        self.assertAlmostEqual(0.92 * ch.sum(), dis.sum() / 0.92, places=5)

    def test_storage_adds_welfare_and_cuts_peak_price(self):
        self.assertGreater(self.peak["system_saving_usd"], 0.0)
        self.assertLess(self.peak["prices_cleared"].max(), self.peak["prices_without_storage"].max())

    def test_zero_power_battery_changes_nothing(self):
        pv = dict(PARAMS, battery_power_mw=0.0, battery_energy_mwh=0.0)
        s = md.storage_price_effect(self.fleet, self.days["summer"]["load_mw"], pv)
        self.assertAlmostEqual(s["system_saving_usd"], 0.0, places=4)
        np.testing.assert_allclose(s["prices_cleared"], s["prices_without_storage"], atol=1e-6)

    def test_competitive_storage_earns_no_more_than_its_scarcity_rent(self):
        # Cleared storage profit equals the value of its binding power and energy limits
        # and is never negative; on the summer day it is price-setting at both ends.
        s = md.storage_price_effect(self.fleet, self.days["summer"]["load_mw"], PARAMS,
                                    price_taker_solver=self.solver)
        self.assertGreaterEqual(s["cleared_usd"], -1e-4)
        self.assertAlmostEqual(s["cleared_usd"], 0.0, delta=1.0)
        self.assertAlmostEqual(s["prices_cleared"].max(), 60.0 / (0.92 * 0.92), places=3)


class Step5TwoZone(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fleet = md.load_fleet()

    def rows(self, limit, taus):
        return {r["carbon_price"]: r for r in md.two_zone_carbon_sweep(self.fleet, 200.0, 800.0, limit, taus)}

    def test_congested_case_by_hand(self):
        r = self.rows(250.0, [0.0])[0.0]
        self.assertAlmostEqual(r["price_West"], 20.0, places=6)
        self.assertAlmostEqual(r["price_East"], 60.0, places=6)
        self.assertAlmostEqual(r["flow_mw"], 250.0, places=6)
        self.assertAlmostEqual(r["congestion_rent_usd"], 40.0 * 250.0, places=4)
        self.assertAlmostEqual(r["line_shadow_price"], 40.0, places=6)
        self.assertTrue(r["line_binding"])

    def test_carbon_pass_through_is_locational(self):
        r = self.rows(250.0, [25.0])[25.0]
        self.assertAlmostEqual(r["price_West"], 20 + 25 * 0.90, places=6)
        self.assertAlmostEqual(r["price_East"], 60 + 25 * 0.10, places=6)
        self.assertAlmostEqual(r["congestion_rent_usd"], 20.0 * 250.0, places=4)

    def test_high_carbon_price_unloads_line(self):
        r = self.rows(250.0, [100.0])[100.0]
        self.assertAlmostEqual(r["flow_mw"], 100.0, places=6)
        self.assertAlmostEqual(r["price_West"], r["price_East"], places=6)
        self.assertAlmostEqual(r["line_shadow_price"], 0.0, places=6)

    def test_unlimited_line_matches_single_zone(self):
        r = self.rows(10000.0, [25.0])[25.0]
        one = md.clear_market(self.fleet, [1000.0], carbon_price=25.0)
        self.assertAlmostEqual(r["price_West"], one["lmp"]["system"][0], places=6)
        self.assertAlmostEqual(r["price_East"], one["lmp"]["system"][0], places=6)

    def test_zonal_lmp_equals_finite_difference(self):
        load = {"West": [200.0], "East": [800.0]}
        r = md.clear_market(self.fleet, load, carbon_price=25.0, line_limit_mw=250.0, shed_price=1e5)
        for zone in ("West", "East"):
            fd = md.finite_difference_price(self.fleet, load, 0, zone=zone, carbon_price=25.0,
                                            line_limit_mw=250.0, shed_price=1e5)
            self.assertAlmostEqual(r["lmp"][zone][0], fd, places=5)

    def test_shadow_price_is_price_difference(self):
        for limit in (100.0, 250.0):
            for r in self.rows(limit, [0.0, 25.0, 100.0]).values():
                self.assertAlmostEqual(r["line_shadow_price"], abs(r["price_East"] - r["price_West"]), places=5)


class Smoke(unittest.TestCase):
    def test_run_writes_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            import sys
            argv = sys.argv
            sys.argv = ["run.py", "--output-dir", tmp]
            try:
                from contextlib import redirect_stdout
                import io
                with redirect_stdout(io.StringIO()):
                    run.main()
            finally:
                sys.argv = argv
            names = {p.name for p in Path(tmp).iterdir()}
        for n in ("step0_benchmark.csv", "step1_carbon_sweep_1000mw.csv", "step2_dr_cases.csv",
                  "step3_design_totals.csv", "step3_sensitivity.csv", "step4_storage_summary.csv",
                  "step4_battery_size_sensitivity.csv", "step5_two_zone_carbon_sweep.csv"):
            self.assertIn(n, names)


if __name__ == "__main__":
    unittest.main()
