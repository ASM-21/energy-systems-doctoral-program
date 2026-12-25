import unittest
from fractions import Fraction

from selection_adjustment import (
    EXAMPLE_CELLS,
    ipw_effects,
    naive_difference,
    regression_and_ovb,
    standardized_effects,
)


class SelectionAdjustmentTests(unittest.TestCase):
    def test_example_hand_values(self):
        self.assertEqual(naive_difference(EXAMPLE_CELLS), Fraction(1, 4))
        effects = standardized_effects(EXAMPLE_CELLS)
        self.assertEqual(effects["ate"], Fraction(3, 25))
        self.assertEqual(effects["att"], Fraction(11, 100))
        self.assertEqual(effects["atu"], Fraction(13, 100))

    def test_ipw_matches_g_formula_in_saturated_cells(self):
        g = standardized_effects(EXAMPLE_CELLS)
        w = ipw_effects(EXAMPLE_CELLS)
        self.assertEqual(g["ate"], w["ate"])
        self.assertEqual(g["att"], w["att"])

    def test_ovb_identity_and_variance_weighting(self):
        reg = regression_and_ovb(EXAMPLE_CELLS)
        self.assertTrue(reg["identity_holds"])
        self.assertEqual(reg["beta_short"], naive_difference(EXAMPLE_CELLS))
        self.assertEqual(reg["beta_long"], Fraction(59, 500))
        self.assertEqual(reg["beta_long"], reg["conditional_variance_weighted_effect"])
        self.assertEqual(reg["delta_x_on_d"], Fraction(-2, 5))
        # With a binary X the centered interacted regression recovers the ATE.
        self.assertEqual(reg["beta_interacted_centered"], Fraction(3, 25))

    def test_constant_effect_makes_all_estimands_agree(self):
        cells = [
            {"x": 0, "n": 50, "treated": 10, "mean_treated": "0.9", "mean_control": "0.7"},
            {"x": 1, "n": 80, "treated": 60, "mean_treated": "0.6", "mean_control": "0.4"},
            {"x": 2, "n": 30, "treated": 15, "mean_treated": "0.5", "mean_control": "0.3"},
        ]
        effects = standardized_effects(cells)
        self.assertEqual(effects["ate"], Fraction(1, 5))
        self.assertEqual(effects["att"], Fraction(1, 5))
        reg = regression_and_ovb(cells)
        # With three cells, a linear X term is not saturated, but a constant
        # effect still makes the variance-weighted average equal 0.2.
        self.assertEqual(reg["conditional_variance_weighted_effect"], Fraction(1, 5))
        self.assertTrue(reg["identity_holds"])

    def test_overlap_and_input_checks(self):
        with self.assertRaises(ValueError):
            standardized_effects([{"x": 0, "n": 10, "treated": 10,
                                   "mean_treated": "0.5", "mean_control": "0.5"}])
        with self.assertRaises(ValueError):
            standardized_effects([])
        with self.assertRaises(ValueError):
            naive_difference([
                {"x": 0, "n": 10, "treated": 5, "mean_treated": "1", "mean_control": "0"},
                {"x": 0, "n": 10, "treated": 5, "mean_treated": "1", "mean_control": "0"},
            ])


if __name__ == "__main__":
    unittest.main()
