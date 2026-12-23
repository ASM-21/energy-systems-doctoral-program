import unittest

import transmission_planning as tp
from transmission_planning import Block, Offer


SIMPLE = [Offer("w", "West", 500.0, 10.0), Offer("e", "East", 500.0, 50.0)]


def identity_gap(before, after):
    b = tp.benefits(before, after)
    parts = (
        sum(b["load_payment_savings"].values())
        + b["avoided_outage_cost"]
        + sum(b["generator_rent_change"].values())
        + b["congestion_rent_change"]
    )
    return b["societal"] - parts


class ClearingTests(unittest.TestCase):
    def test_uncongested_single_price(self):
        c = tp.clear_block(SIMPLE, Block("b", 1, {"West": 100, "East": 200}), limit_mw=300)
        self.assertEqual(c["prices"], {"West": 10.0, "East": 10.0})
        self.assertAlmostEqual(c["flow_west_to_east_mw"], 200.0)
        self.assertAlmostEqual(c["production_cost_per_hour"], 3000.0)

    def test_congested_prices_separate(self):
        c = tp.clear_block(SIMPLE, Block("b", 1, {"West": 100, "East": 300}), limit_mw=150)
        self.assertAlmostEqual(c["flow_west_to_east_mw"], 150.0)
        self.assertEqual(c["prices"], {"West": 10.0, "East": 50.0})
        self.assertAlmostEqual(c["dispatch"]["e"], 150.0)
        s = tp.settle(SIMPLE, Block("b", 1, {"West": 100, "East": 300}), c)
        self.assertAlmostEqual(s["congestion_rent"], 150 * 40)

    def test_reverse_flow(self):
        offers = [Offer("w", "West", 500.0, 60.0), Offer("e", "East", 500.0, 20.0)]
        c = tp.clear_block(offers, Block("b", 1, {"West": 300, "East": 100}), limit_mw=100)
        self.assertAlmostEqual(c["flow_west_to_east_mw"], -100.0)
        self.assertEqual(c["prices"], {"West": 60.0, "East": 20.0})

    def test_shortage_priced_at_cap_valued_at_voll(self):
        b = Block("b", 2, {"West": 100, "East": 700})
        c = tp.clear_block(SIMPLE, b, limit_mw=100, voll=10_000, shortage_price=2_000)
        self.assertAlmostEqual(c["unserved_mw"]["East"], 100.0)
        self.assertEqual(c["prices"]["East"], 2_000.0)
        self.assertAlmostEqual(c["outage_cost_per_hour"], 1_000_000.0)

    def test_exporter_short_of_export(self):
        # West can export only 50 MW even though the tie allows 400.
        offers = [Offer("w", "West", 150.0, 10.0), Offer("e", "East", 300.0, 50.0)]
        c = tp.clear_block(offers, Block("b", 1, {"West": 100, "East": 400}), limit_mw=400)
        self.assertAlmostEqual(c["flow_west_to_east_mw"], 50.0)
        self.assertAlmostEqual(c["unserved_mw"]["East"], 50.0)
        self.assertAlmostEqual(c["unserved_mw"]["West"], 0.0)

    def test_validation(self):
        with self.assertRaises(ValueError):
            tp.clear_block(SIMPLE, Block("b", 0, {"West": 1, "East": 1}), 10)
        with self.assertRaises(ValueError):
            tp.clear_block(SIMPLE, Block("b", 1, {"West": -1, "East": 1}), 10)
        with self.assertRaises(ValueError):
            tp.clear_block(SIMPLE, Block("b", 1, {"West": 1, "East": 1}), -1)
        with self.assertRaises(ValueError):
            tp.clear_block([Offer("x", "North", 1, 1)], Block("b", 1, {"West": 1, "East": 1}), 1)
        with self.assertRaises(ValueError):
            tp.clear_block(SIMPLE, Block("b", 1, {"West": 1, "East": 1}), 1, voll=100, shortage_price=200)
        with self.assertRaises(ValueError):
            tp.allocate(1.0, {"West": 0.0, "East": 0.0})


class BenefitTests(unittest.TestCase):
    def test_surplus_identity_all_scenarios(self):
        for name, kw in tp.SCENARIOS.items():
            sc = tp.scenario_case(**kw)
            self.assertAlmostEqual(identity_gap(sc["before"], sc["after"]), 0.0, delta=1e-3, msg=name)

    def test_more_transfer_never_raises_total_cost(self):
        offers, blocks = tp.default_offers(), tp.default_blocks()
        costs = []
        for limit in (0, 150, 300, 450, 600, 900):
            a = tp.annual_outcomes(offers, blocks, limit)
            costs.append(a["production_cost"] + a["outage_cost"])
        self.assertTrue(all(x >= y - 1e-6 for x, y in zip(costs, costs[1:])))

    def test_allocations_sum_to_revenue_requirement(self):
        r = tp.default_case()
        for rule, alloc in r["allocations"].items():
            self.assertAlmostEqual(sum(alloc.values()), tp.UPGRADE_REVENUE_REQUIREMENT, places=3, msg=rule)


class DefaultCaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = tp.default_case()

    def test_published_numbers(self):
        b = self.r["base_benefits"]
        self.assertAlmostEqual(b["production_cost_savings"], 41_695_800.0, places=1)
        self.assertAlmostEqual(b["avoided_outage_cost"], 6_000_000.0, places=1)
        self.assertAlmostEqual(b["societal"], 47_695_800.0, places=1)
        self.assertAlmostEqual(b["load_payment_savings"]["West"], -27_329_100.0, places=1)
        self.assertAlmostEqual(b["load_payment_savings"]["East"], 197_863_500.0, places=1)
        self.assertAlmostEqual(b["generator_rent_change"]["West"], 77_543_400.0, places=1)
        self.assertAlmostEqual(b["generator_rent_change"]["East"], -153_651_000.0, places=1)
        self.assertAlmostEqual(b["congestion_rent_change"], -52_731_000.0, places=1)
        self.assertAlmostEqual(self.r["base_benefit_cost_ratio"], 47_695_800 / 35_000_000)
        self.assertEqual(self.r["congested_hours_before"], 8760)
        self.assertEqual(self.r["congested_hours_after"], 3610)

    def test_block_prices(self):
        before = [(x["price_west"], x["price_east"]) for x in self.r["base_before_blocks"]]
        after = [(x["price_west"], x["price_east"]) for x in self.r["base_after_blocks"]]
        self.assertEqual(before, [(25.0, 2000.0), (25.0, 90.0), (25.0, 55.0), (25.0, 40.0)])
        self.assertEqual(after, [(90.0, 90.0), (55.0, 55.0), (40.0, 40.0), (25.0, 40.0)])

    def test_scenario_ratios(self):
        s = {k: round(v["benefit_cost_ratio"], 3) for k, v in self.r["scenarios"].items()}
        self.assertEqual(s, {"Base": 1.363, "Low gas": 0.524, "High gas": 2.481, "Wind growth": 1.809, "Load growth": 1.655})

    def test_allocation_shares(self):
        lr = self.r["allocations"]["load_ratio_share"]
        self.assertAlmostEqual(lr["West"], 5_983_587.468, places=2)
        self.assertEqual(self.r["allocations"]["beneficiary_pays_load_savings"]["West"], 0.0)
        self.assertAlmostEqual(self.r["allocations"]["hybrid_50_50"]["East"], 32_008_206.266, places=2)


if __name__ == "__main__":
    unittest.main()
