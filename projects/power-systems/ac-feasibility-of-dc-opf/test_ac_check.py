import math
import unittest

import ac_check as ac
from ac_check import Branch, Case


def lossless_case(pf=1.0):
    return Case(
        branches=(Branch(1, 2, 0.0, 0.10, 60.0), Branch(1, 3, 0.0, 0.20, 60.0), Branch(2, 3, 0.0, 0.10, 60.0)),
        power_factor=pf,
    )


class NetworkTests(unittest.TestCase):
    def test_ybus_rows_sum_to_zero(self):
        y = ac.ybus(Case())
        for row in y:
            self.assertAlmostEqual(abs(sum(row)), 0.0, places=12)

    def test_dc_flows_match_problem_set_2(self):
        f = ac.dc_flows(260 / 3, 0.0, Case())
        self.assertAlmostEqual(f["1-2"], 60.0, places=9)
        self.assertAlmostEqual(f["1-3"], 160 / 3, places=9)
        self.assertAlmostEqual(f["2-3"], 140 / 3, places=9)

    def test_lossless_ac_is_close_to_dc(self):
        r = ac.ac_power_flow(lossless_case(), 260 / 3, 0.0)
        self.assertAlmostEqual(r["losses_mw"], 0.0, places=8)
        self.assertAlmostEqual(r["gen_mw"][1], 340 / 3, places=6)
        dc = ac.dc_flows(260 / 3, 0.0, Case())
        for k, v in dc.items():
            self.assertAlmostEqual(r["flows"][k]["p_from_mw"], v, delta=0.02 * v)


class PowerFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = ac.ac_power_flow(Case(), 260 / 3, 0.0)

    def test_energy_balance(self):
        gen = sum(self.r["gen_mw"].values())
        self.assertAlmostEqual(gen - 200.0, self.r["losses_mw"], places=6)
        self.assertGreater(self.r["losses_mw"], 0)

    def test_converges_quickly_and_voltages_sensible(self):
        self.assertLessEqual(self.r["iterations"], 6)
        self.assertAlmostEqual(self.r["voltage_pu"][2], 1.0, places=9)
        self.assertTrue(0.9 < self.r["voltage_pu"][3] < 1.0)

    def test_dc_dispatch_is_mva_infeasible(self):
        self.assertGreater(self.r["flows"]["1-2"]["mva_max_end"], 60.0)
        self.assertGreater(self.r["max_loading_pct"], 100.0)

    def test_pv_bus3_when_g3_runs(self):
        r = ac.ac_power_flow(Case(), 60.0, 30.0)
        self.assertAlmostEqual(r["voltage_pu"][3], 1.0, places=9)

    def test_invalid_power_factor(self):
        with self.assertRaises(ValueError):
            ac.ac_power_flow(Case(power_factor=0.0), 50.0, 0.0)


class EconomicsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = ac.default_case()

    def test_loss_factors_rise_with_distance(self):
        m = self.d["marginal_loss_factors"]
        self.assertGreater(m[2], 1.0)
        self.assertGreater(m[3], m[2])

    def test_redispatch_restores_limit_at_least_cost(self):
        fix = self.d["mva_feasible_redispatch"]
        self.assertLessEqual(fix["max_loading_pct"], 100.0)
        self.assertGreater(fix["max_loading_pct"], 99.99)
        self.assertGreater(fix["g2_mw"], 260 / 3)
        self.assertGreater(self.d["redispatch_cost_increase_per_hour"], 0)

    def test_power_factor_effects(self):
        base = self.d["ac_at_dc_dispatch"]
        self.assertLess(self.d["unity_pf_at_dc_dispatch"]["losses_mw"], base["losses_mw"])
        self.assertGreater(self.d["pf_090_at_dc_dispatch"]["losses_mw"], base["losses_mw"])
        self.assertLess(self.d["pf_090_at_dc_dispatch"]["voltage_pu"][3], base["voltage_pu"][3])

    def test_published_numbers(self):
        d = ac._round(self.d)
        a = d["ac_at_dc_dispatch"]
        self.assertAlmostEqual(a["losses_mw"], 1.2904, places=3)
        self.assertAlmostEqual(a["flows"]["1-2"]["mva_max_end"], 61.3455, places=3)
        self.assertAlmostEqual(a["voltage_pu"]["3"], 0.9678, places=3)
        self.assertAlmostEqual(a["gen_mvar"]["2"], 69.3063, places=2)
        self.assertAlmostEqual(d["mva_feasible_redispatch"]["g2_mw"], 88.426, delta=0.002)
        self.assertAlmostEqual(d["redispatch_cost_increase_per_hour"], 52.35, delta=0.1)
        self.assertAlmostEqual(d["ac_minus_dc_cost_at_dc_dispatch"], 25.81, delta=0.01)
        self.assertAlmostEqual(d["dc_equivalent_limit_12_mw"], 58.68, delta=0.01)
        self.assertAlmostEqual(d["dc_equivalent_limit_12_mw_unity_pf"], 59.08, delta=0.01)
        g2_mva = math.hypot(260 / 3, a["gen_mvar"]["2"])
        self.assertGreater(g2_mva, 100.0)


if __name__ == "__main__":
    unittest.main()
