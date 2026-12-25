import json
import tempfile
import unittest
from pathlib import Path

import acpf
import validation

HERE = Path(__file__).resolve().parent


class NodalBalance(unittest.TestCase):
    def test_branch_sums_match_ybus_and_specification(self):
        buses, branches = acpf.load_case(HERE / "data")
        res = acpf.newton_raphson(buses, branches)
        b = validation.nodal_balance_residual(res, buses, branches)
        self.assertLess(b["max_abs_branch_vs_ybus_pu"], 1e-12)
        self.assertLess(b["max_abs_branch_vs_specified_pu"], 1e-9)
        self.assertAlmostEqual(b["loss_from_branches_pu"], b["loss_from_injections_pu"], places=12)

    def test_feeder_balance_at_the_thermal_limit(self):
        buses, branches = acpf.feeder_case(validation.FEEDER_DATA, 4, 900, v_base_kv=12.47)
        res = acpf.newton_raphson(buses, branches)
        b = validation.nodal_balance_residual(res, buses, branches)
        self.assertLess(b["max_abs_branch_vs_specified_pu"], 1e-9)

    def test_detects_an_unconverged_state(self):
        # A flat start is not a solution of a loaded case: the check must see it.
        buses, branches = acpf.load_case(HERE / "data")
        res = acpf.newton_raphson(buses, branches, max_iterations=0)
        self.assertFalse(res["converged"])
        b = validation.nodal_balance_residual(res, buses, branches)
        self.assertGreater(b["max_abs_branch_vs_specified_pu"], 1e-3)


class ScreenErrorEnvelope(unittest.TestCase):
    def test_12_47_kv_error_is_small_and_hosting_answer_agrees(self):
        e = validation.screen_error_envelope(12.47, step_kw=50)
        self.assertEqual(e["ac_converged_points"], e["points"])
        self.assertLess(e["max_abs_max_v_error_pu"], 0.002)
        self.assertTrue(e["screen_never_below_ac_max_v"])
        self.assertEqual((e["first_failure_screen_kw"], e["first_failure_ac_kw"]), (900, 900))

    def test_4_16_kv_error_is_large_outside_band_but_small_inside(self):
        e = validation.screen_error_envelope(4.16, step_kw=10)
        self.assertGreater(e["max_abs_max_v_error_pu"], 0.05)
        self.assertLess(e["max_abs_max_v_error_in_band_pu"], 0.005)
        self.assertTrue(e["screen_never_below_ac_max_v"])
        self.assertEqual((e["first_failure_screen_kw"], e["first_failure_ac_kw"]), (720, 760))

    def test_newton_stays_fast_over_the_operating_sweep(self):
        for kv in (12.47, 4.16):
            self.assertLessEqual(validation.screen_error_envelope(kv)["max_ac_iterations"], 6)


class ConvergenceBoundary(unittest.TestCase):
    def test_der_boundary_is_far_beyond_hosting_and_physically_meaningless(self):
        c = validation.der_convergence_boundary(4.16, coarse_step_kw=1000, resolution_kw=50)
        self.assertIsNotNone(c["coarse_first_fail"])
        # Newton keeps converging more than 20 times past the 760 kW AC answer...
        self.assertGreater(c["coarse_last_ok"], 20 * 760)
        # ...to voltages no feeder could operate at: convergence is not validity.
        self.assertGreater(c["max_v_at_coarse_last_ok_pu"], 1.5)
        self.assertLessEqual(c["last_converged"], c["first_failed"])
        self.assertGreaterEqual(c["last_converged"], c["coarse_last_ok"])

    def test_load_boundary_ends_near_voltage_collapse(self):
        c = validation.load_convergence_boundary(4.16, resolution=0.05)
        self.assertGreater(c["last_converged"], 1.0)
        self.assertLess(c["min_v_at_last_converged_pu"], 0.6)
        self.assertGreater(c["iterations_at_last_converged"], 5)

    def test_locator_brackets_a_known_threshold(self):
        out = validation._locate_boundary(lambda x: x < 7.3, 1.0, 0.01, 100)
        self.assertEqual((out["coarse_last_ok"], out["coarse_first_fail"]), (7.0, 8.0))
        self.assertLess(out["first_failed"] - out["last_converged"], 0.01 + 1e-12)
        self.assertLess(out["last_converged"], 7.3)
        self.assertGreaterEqual(out["first_failed"], 7.3)

    def test_locator_reports_no_failure_within_limit(self):
        out = validation._locate_boundary(lambda x: True, 1.0, 0.1, 5)
        self.assertIsNone(out["first_failed"])
        self.assertEqual(out["last_converged"], 5.0)


class Summary(unittest.TestCase):
    def test_run_all_writes_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            s = validation.run_all(Path(tmp))
            data = json.loads((Path(tmp) / "validation_summary.json").read_text())
        self.assertEqual(len(data["screen_error_envelopes"]), 4)
        self.assertEqual(s["screen_error_envelopes"][1]["first_failure_ac_kw"], 760)


if __name__ == "__main__":
    unittest.main()
