import json
import math
import subprocess
import sys
import unittest
from pathlib import Path

import climate_damages as cd

BOXES = cd.CASE["boxes"]


class FlowPollutantTest(unittest.TestCase):
    def test_default_numbers(self):
        out = cd.pigouvian_flow(120, 0.4, 0.2)
        self.assertAlmostEqual(out["e_free"], 300)
        self.assertAlmostEqual(out["e_opt"], 200)
        self.assertAlmostEqual(out["tax"], 40)
        self.assertAlmostEqual(out["dwl_no_policy"], 3000)

    def test_tax_equals_marginal_benefit_at_optimum(self):
        a, b, d = 90.0, 0.3, 0.45
        out = cd.pigouvian_flow(a, b, d)
        self.assertAlmostEqual(a - b * out["e_opt"], out["tax"])
        self.assertAlmostEqual(cd.flow_outcome_at_tax(out["tax"], a, b, d)["emissions"], out["e_opt"])

    def test_optimum_beats_a_grid(self):
        a, b, d = 120.0, 0.4, 0.2
        best = max((cd.flow_welfare(e / 10, a, b, d), e / 10) for e in range(0, 3001))
        self.assertAlmostEqual(best[1], cd.pigouvian_flow(a, b, d)["e_opt"], places=6)

    def test_dwl_is_the_triangle(self):
        a, b, d = 120.0, 0.4, 0.2
        out = cd.pigouvian_flow(a, b, d)
        triangle = 0.5 * (out["e_free"] - out["e_opt"]) * d * out["e_free"]
        self.assertAlmostEqual(out["dwl_no_policy"], triangle)

    def test_average_damage_tax_loss(self):
        out = cd.flow_outcome_at_tax(20, 120, 0.4, 0.2)
        self.assertAlmostEqual(out["emissions"], 250)
        self.assertAlmostEqual(out["loss_vs_optimum"], 0.5 * 50 * (0.2 * 250 - (120 - 0.4 * 250)))

    def test_bad_inputs(self):
        with self.assertRaises(ValueError):
            cd.pigouvian_flow(0, 1, 1)


class StockPollutantTest(unittest.TestCase):
    def test_closed_form_matches_long_sum(self):
        for m, r, delta, g in [(2, 0.03, 0.01, 0.0), (2, 0.03, 0.01, 0.01), (5, 0.05, 0.2, 0.02)]:
            y = (1 + g) * (1 - delta) / (1 + r)
            s = sum(m * (1 + g) / (1 + r) * y ** (t - 1) for t in range(1, 20001))
            self.assertAlmostEqual(cd.stock_scc(m, r, delta, g), s, places=6)

    def test_no_growth_is_m_over_r_plus_delta(self):
        self.assertAlmostEqual(cd.stock_scc(2, 0.03, 0.01), 2 / 0.04)
        self.assertAlmostEqual(cd.stock_scc_continuous(2, 0.03, 0.01), 50)

    def test_divergent_case_raises(self):
        with self.assertRaises(ValueError):
            cd.stock_scc(1, 0.01, 0.0, 0.02)


class ImpulseAndPVTest(unittest.TestCase):
    def test_boxes_start_at_one(self):
        self.assertAlmostEqual(cd.airborne_fraction(0, BOXES), 1.0)
        self.assertAlmostEqual(cd.airborne_fraction(10**6, BOXES), 0.2, places=9)

    def test_closed_form_matches_year_by_year_sum(self):
        for r in (0.01, 0.02, 0.05):
            for g in (0.0, 0.015, 0.03):
                for h in (1, 37, 100, 300):
                    self.assertAlmostEqual(cd.pv_damages(1.5, g, r, BOXES, h),
                                           cd.pv_damages_sum(1.5, g, r, BOXES, h), places=8)

    def test_unit_ratio_box(self):
        # r == g and a permanent box: each year contributes a * m0.
        self.assertAlmostEqual(cd.pv_damages(2.0, 0.02, 0.02, [(1.0, None)], 50), 100.0)

    def test_infinite_horizon_limit(self):
        inf = cd.pv_damages(1.5, 0.015, 0.03, BOXES, None)
        self.assertAlmostEqual(cd.pv_damages(1.5, 0.015, 0.03, BOXES, 5000), inf, places=6)
        with self.assertRaises(ValueError):
            cd.pv_damages(1.5, 0.03, 0.02, BOXES, None)

    def test_pv_falls_and_tail_share_falls_with_rate(self):
        rates = [0.015, 0.02, 0.025, 0.03, 0.05]
        pvs = [cd.pv_damages(1.5, 0.015, r, BOXES, 300) for r in rates]
        shares = [cd.share_beyond(1.5, 0.015, r, BOXES, 100, 300) for r in rates]
        self.assertEqual(pvs, sorted(pvs, reverse=True))
        self.assertEqual(shares, sorted(shares, reverse=True))

    def test_eta_one_keeps_permanent_box_pv_fixed(self):
        # With eta = 1, r - g = rho: (1+g)/(1+r) barely moves with g.
        vals = [cd.pv_damages(1.0, g, cd.ramsey_rate(0.005, 1.0, g), [(1.0, None)], 300)
                for g in (0.01, 0.015, 0.02)]
        self.assertLess(max(vals) / min(vals) - 1, 0.01)


class UncertainRateTest(unittest.TestCase):
    def test_ce_rate_declines_to_lowest(self):
        rates = [cd.certainty_equivalent_rate([0.01, 0.05], [0.5, 0.5], t) for t in (1, 10, 100, 1000, 5000)]
        self.assertEqual(rates, sorted(rates, reverse=True))
        self.assertAlmostEqual(rates[-1], 0.01, places=3)
        self.assertLess(rates[0], 0.03)

    def test_expected_factor_exceeds_mean_rate(self):
        hi = cd.pv_damages_uncertain_rate(1.5, 0.015, [0.01, 0.05], [0.5, 0.5], BOXES, 300)
        lo = cd.pv_damages(1.5, 0.015, 0.03, BOXES, 300)
        self.assertGreater(hi, lo)  # Jensen: E[(1+r)^-t] >= (1+E r)^-t

    def test_probabilities_checked(self):
        with self.assertRaises(ValueError):
            cd.certainty_equivalent_rate([0.01, 0.05], [0.5, 0.6], 10)


class CliTest(unittest.TestCase):
    def test_cli_writes_reproducible_json(self):
        here = Path(__file__).resolve().parent
        out = here / "_test_out.json"
        try:
            subprocess.run([sys.executable, "climate_damages.py", "--output-json", str(out)],
                           cwd=here, check=True, capture_output=True)
            data = json.loads(out.read_text())
            self.assertTrue(data["synthetic_data"])
            self.assertEqual(data["flow"]["tax"], 40.0)
            self.assertEqual(data, json.loads(json.dumps(cd._round(cd.run_case()))))
        finally:
            if out.exists():
                out.unlink()


class SolutionNumbersTest(unittest.TestCase):
    """Figures quoted in the Y3-01 Problem Set 1 solution notes."""

    def test_problem_3_and_4_figures(self):
        out = cd.run_case()
        c = out["constant_rates"]
        self.assertEqual([round(c[k]["pv_horizon"], 2) for k in sorted(c)], [194.32, 112.85, 76.2, 57.08, 29.12])
        self.assertEqual([round(100 * c[k]["share_after_100"], 1) for k in sorted(c)], [55.8, 38.4, 24.5, 15.1, 2.1])
        self.assertEqual(round(cd.pv_damages(1.5, 0.015, 0.02, BOXES, None), 2), 131.38)
        u = out["uncertain_rate"]
        self.assertEqual(round(u["pv_expected_factor"], 2), 216.62)
        self.assertEqual([round(100 * u["ce_rate_by_year"][t], 2) for t in ("1", "10", "50", "100", "200", "300")],
                         [2.96, 2.79, 2.14, 1.68, 1.35, 1.23])
        r = out["ramsey"]
        self.assertEqual(round(r["rho_0.005_eta_2.0"]["g_0.020"]["pv_horizon"], 2), 38.45)
        self.assertEqual(round(out["stock"]["g_0.010"]["discrete"], 2), 67.11)


if __name__ == "__main__":
    unittest.main()
