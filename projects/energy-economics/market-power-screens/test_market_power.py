import unittest

from market_power import (
    COURNOT_A,
    COURNOT_B,
    COURNOT_COSTS,
    DEFAULT_UNITS,
    OFFER_CAP,
    PEAK_DEMAND_MW,
    SHOULDER_DEMAND_MW,
    Unit,
    clear_market,
    cost_based_mitigation,
    cournot,
    cournot_welfare,
    hhi,
    jointly_pivotal,
    owner_capacity,
    pivotal_owners,
    residual_supply_index,
    withholding_scenarios,
)


class ClearingTests(unittest.TestCase):
    def test_competitive_peak_benchmark(self):
        c = clear_market(DEFAULT_UNITS, PEAK_DEMAND_MW)
        self.assertAlmostEqual(c.price, 45.0)
        self.assertEqual(c.marginal_unit, "B2")
        self.assertAlmostEqual(c.dispatch["B2"], 200.0)
        self.assertAlmostEqual(sum(c.dispatch.values()), PEAK_DEMAND_MW)
        self.assertAlmostEqual(c.shortfall_mw, 0.0)

    def test_competitive_shoulder_benchmark(self):
        c = clear_market(DEFAULT_UNITS, SHOULDER_DEMAND_MW)
        self.assertAlmostEqual(c.price, 35.0)
        self.assertEqual(c.marginal_unit, "A2")
        self.assertAlmostEqual(c.dispatch["A2"], 300.0)

    def test_dispatch_respects_capacity_and_merit_order(self):
        c = clear_market(DEFAULT_UNITS, PEAK_DEMAND_MW)
        for unit in DEFAULT_UNITS:
            self.assertLessEqual(c.dispatch[unit.name], unit.capacity_mw + 1e-9)
            if c.dispatch[unit.name] > 0:
                self.assertLessEqual(unit.marginal_cost, c.price)
            if unit.marginal_cost < c.price:
                self.assertAlmostEqual(c.dispatch[unit.name], unit.capacity_mw)

    def test_shortage_prices_at_cap(self):
        c = clear_market(DEFAULT_UNITS, 5200.0)
        self.assertAlmostEqual(c.price, OFFER_CAP)
        self.assertAlmostEqual(c.shortfall_mw, 200.0)

    def test_offer_above_cap_rejected(self):
        with self.assertRaises(ValueError):
            clear_market(DEFAULT_UNITS, 1000.0, offers={"A1": OFFER_CAP + 1})


class StructuralScreenTests(unittest.TestCase):
    def test_capacity_shares_and_hhi(self):
        caps = owner_capacity(DEFAULT_UNITS)
        self.assertEqual(caps, {"A": 1800.0, "B": 1200.0, "C": 900.0, "D": 600.0, "E": 500.0})
        self.assertAlmostEqual(hhi(caps), 2440.0)
        dispatched = clear_market(DEFAULT_UNITS, PEAK_DEMAND_MW).owner_output(DEFAULT_UNITS)
        self.assertAlmostEqual(hhi({k: v for k, v in dispatched.items() if v > 0}), 2762.5)

    def test_rsi_and_pivotal_owners(self):
        rsi = residual_supply_index(DEFAULT_UNITS, PEAK_DEMAND_MW)
        self.assertAlmostEqual(rsi["A"], 0.80)
        self.assertAlmostEqual(rsi["B"], 0.95)
        self.assertAlmostEqual(rsi["C"], 1.025)
        self.assertEqual(pivotal_owners(DEFAULT_UNITS, PEAK_DEMAND_MW), ["A", "B"])
        self.assertEqual(pivotal_owners(DEFAULT_UNITS, SHOULDER_DEMAND_MW), [])
        self.assertAlmostEqual(residual_supply_index(DEFAULT_UNITS, SHOULDER_DEMAND_MW)["A"], 3200 / 3000)

    def test_joint_pivotality_when_no_single_owner_is_pivotal(self):
        self.assertFalse(jointly_pivotal(DEFAULT_UNITS, SHOULDER_DEMAND_MW, 1))
        self.assertTrue(jointly_pivotal(DEFAULT_UNITS, SHOULDER_DEMAND_MW, 2))

    def test_pivotal_definition_matches_clearing_without_owner(self):
        for demand in (2500.0, 3000.0, 3500.0, 4000.0, 4500.0):
            pivotal = set(pivotal_owners(DEFAULT_UNITS, demand))
            for owner in owner_capacity(DEFAULT_UNITS):
                others = [u for u in DEFAULT_UNITS if u.owner != owner]
                short = clear_market(others, demand).shortfall_mw > 1e-9
                self.assertEqual(short, owner in pivotal, (demand, owner))


class WithholdingTests(unittest.TestCase):
    def setUp(self):
        self.results = withholding_scenarios()

    def test_peak_withholding_profits(self):
        cases = self.results["peak"]["cases"]
        self.assertAlmostEqual(cases["competitive"]["owner_profit"], 30000.0)
        self.assertAlmostEqual(cases["withhold_A2"]["price"], 60.0)
        self.assertAlmostEqual(cases["withhold_A2"]["owner_profit"], 40000.0)
        self.assertAlmostEqual(cases["offer_A2_at_59"]["price"], 59.0)
        self.assertAlmostEqual(cases["offer_A2_at_59"]["owner_profit"], 46200.0)
        self.assertAlmostEqual(cases["all_A_at_cap"]["price"], OFFER_CAP)
        self.assertAlmostEqual(cases["all_A_at_cap"]["owner_output_mw"], 800.0)
        self.assertAlmostEqual(cases["all_A_at_cap"]["owner_profit"], 784000.0)

    def test_mitigation_restores_competitive_peak_price(self):
        cases = self.results["peak"]["cases"]
        self.assertAlmostEqual(cases["all_A_at_cap_mitigated"]["price"], 45.0)
        self.assertAlmostEqual(cases["all_A_at_cap_mitigated"]["owner_profit"], 30000.0)

    def test_non_pivotal_owner_can_still_profit_from_withholding(self):
        cases = self.results["shoulder"]["cases"]
        self.assertAlmostEqual(cases["competitive"]["owner_profit"], 15000.0)
        self.assertAlmostEqual(cases["withhold_A2"]["price"], 40.0)
        self.assertAlmostEqual(cases["withhold_A2"]["owner_profit"], 20000.0)

    def test_non_pivotal_owner_offering_at_cap_is_displaced(self):
        cases = self.results["shoulder"]["cases"]
        self.assertAlmostEqual(cases["all_A_at_cap"]["price"], 60.0)
        self.assertAlmostEqual(cases["all_A_at_cap"]["owner_output_mw"], 0.0)
        self.assertAlmostEqual(cases["all_A_at_cap_mitigated"]["price"], 60.0)

    def test_economic_withholding_profit_rises_up_to_next_offer(self):
        profits = []
        for offer in (36.0, 45.0, 50.0, 55.0, 59.0, 59.99):
            c = clear_market(DEFAULT_UNITS, PEAK_DEMAND_MW, offers={"A2": offer})
            profits.append(c.owner_profit(DEFAULT_UNITS)["A"])
        self.assertEqual(profits, sorted(profits))
        above = clear_market(DEFAULT_UNITS, PEAK_DEMAND_MW, offers={"A2": 61.0})
        self.assertAlmostEqual(above.price, 60.0)
        self.assertAlmostEqual(above.owner_profit(DEFAULT_UNITS)["A"], 40000.0)

    def test_mitigation_leaves_non_pivotal_offers_alone(self):
        units = DEFAULT_UNITS + [Unit("F1", "F", 70.0, 100.0)]
        c = cost_based_mitigation(units, SHOULDER_DEMAND_MW, {"E1": 80.0})
        self.assertAlmostEqual(c.price, 35.0)  # A2 still sets price; E1 offer untouched
        self.assertEqual(c.marginal_unit, "A2")


class CournotTests(unittest.TestCase):
    def test_benchmark_equilibrium(self):
        eq = cournot(COURNOT_A, COURNOT_B, COURNOT_COSTS)
        self.assertAlmostEqual(eq["quantities_mw"][0], 3500.0)
        self.assertAlmostEqual(eq["quantities_mw"][1], 2000.0)
        self.assertAlmostEqual(eq["price"], 45.0)
        self.assertAlmostEqual(eq["lerner"][0], 35 / 45)
        self.assertAlmostEqual(eq["lerner"][1], 20 / 45)

    def test_lerner_equals_share_over_elasticity(self):
        eq = cournot(COURNOT_A, COURNOT_B, COURNOT_COSTS)
        for share, lerner in zip(eq["shares"], eq["lerner"]):
            self.assertAlmostEqual(lerner, share / eq["elasticity"])
        weighted = sum(s * l for s, l in zip(eq["shares"], eq["lerner"]))
        self.assertAlmostEqual(weighted, (eq["hhi"] / 10000) / eq["elasticity"])

    def test_no_profitable_unilateral_deviation(self):
        eq = cournot(COURNOT_A, COURNOT_B, COURNOT_COSTS)
        q = eq["quantities_mw"]
        for i, c in enumerate(COURNOT_COSTS):
            def profit(qi):
                total = qi + sum(q[j] for j in range(len(q)) if j != i)
                return (COURNOT_A - COURNOT_B * total - c) * qi
            base = profit(q[i])
            for delta in (-50.0, -1.0, 1.0, 50.0):
                self.assertLess(profit(q[i] + delta), base)

    def test_welfare_decomposition(self):
        w = cournot_welfare(COURNOT_A, COURNOT_B, COURNOT_COSTS)
        self.assertAlmostEqual(w["consumer_surplus"], 151250.0)
        self.assertAlmostEqual(w["producer_surplus"], 162500.0)
        self.assertAlmostEqual(w["efficient_total_surplus"], 405000.0)
        self.assertAlmostEqual(w["deadweight_loss"], 91250.0)
        self.assertAlmostEqual(w["production_inefficiency"], 30000.0)
        self.assertAlmostEqual(w["allocative_loss"], 61250.0)
        self.assertAlmostEqual(w["deadweight_loss"], w["production_inefficiency"] + w["allocative_loss"])

    def test_forward_contract_lowers_price(self):
        eq = cournot(COURNOT_A, COURNOT_B, COURNOT_COSTS, forwards=[1500.0, 0.0])
        self.assertAlmostEqual(eq["quantities_mw"][0], 4500.0)
        self.assertAlmostEqual(eq["quantities_mw"][1], 1500.0)
        self.assertAlmostEqual(eq["price"], 40.0)

    def test_symmetric_n_firm_limit(self):
        for n in (1, 2, 5, 20):
            eq = cournot(COURNOT_A, COURNOT_B, [10.0] * n)
            self.assertAlmostEqual(eq["price"], (COURNOT_A + n * 10.0) / (n + 1))

    def test_corner_case_rejected(self):
        with self.assertRaises(ValueError):
            cournot(COURNOT_A, COURNOT_B, [10.0, 95.0])


if __name__ == "__main__":
    unittest.main()
