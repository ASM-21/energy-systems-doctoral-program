import unittest
from pathlib import Path

import numpy as np

import acpf
import run

HERE = Path(__file__).resolve().parent
FEEDER = HERE.parent / "radial-der-hosting-capacity" / "data"


class TransmissionCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.buses, cls.branches = acpf.load_case(HERE / "data")
        cls.nr = acpf.newton_raphson(cls.buses, cls.branches)

    def test_converges_with_tiny_mismatch(self):
        self.assertTrue(self.nr["converged"])
        self.assertLess(self.nr["mismatch_history"][-1], 1e-10)

    def test_convergence_is_quadratic(self):
        h = self.nr["mismatch_history"]
        self.assertLessEqual(self.nr["iterations"], 5)
        # Each late step should roughly square the previous error.
        self.assertLess(h[2], 10 * h[1] ** 2)

    def test_specified_quantities_are_honoured(self):
        s = self.nr["s_injection"]
        for i, b in enumerate(self.buses):
            if b.kind in ("slack", "pv"):
                self.assertAlmostEqual(self.nr["vm"][i], b.v_set, places=10)
            if b.kind != "slack":
                self.assertAlmostEqual(s[i].real, b.p_gen - b.p_load, places=9)
            if b.kind == "pq":
                self.assertAlmostEqual(s[i].imag, -b.q_load, places=9)
        self.assertAlmostEqual(self.nr["va_deg"][0], 0.0)

    def test_gauss_seidel_agrees(self):
        gs = acpf.gauss_seidel(self.buses, self.branches)
        self.assertTrue(gs["converged"])
        self.assertLess(np.max(np.abs(gs["v"] - self.nr["v"])), 1e-8)
        self.assertGreater(gs["iterations"], self.nr["iterations"])

    def test_losses_match_branch_sum_and_are_positive(self):
        flows = acpf.branch_flows(self.nr, self.buses, self.branches)
        branch_loss = sum(f["loss_p"] for f in flows)
        self.assertAlmostEqual(branch_loss, self.nr["losses"].real, places=10)
        self.assertGreater(branch_loss, 0)

    def test_dc_is_close_but_not_exact(self):
        dc = acpf.dc_angles_deg(self.buses, self.branches)
        err = np.max(np.abs(dc - self.nr["va_deg"]))
        self.assertGreater(err, 1e-3)
        self.assertLess(err, 1.0)

    def test_lossless_flat_case_reduces_to_dc(self):
        buses = [acpf.Bus(1, "slack", 0, 0, 0, 1.0), acpf.Bus(2, "pq", 0.01, 0, 0, 1.0)]
        branches = [acpf.Branch(1, 2, 0.0, 0.1)]
        nr = acpf.newton_raphson(buses, branches)
        dc = acpf.dc_angles_deg(buses, branches)
        self.assertAlmostEqual(nr["va_deg"][1], dc[1], delta=1e-3)


class Validation(unittest.TestCase):
    def test_rejects_two_slacks(self):
        b = [acpf.Bus(1, "slack", 0, 0, 0, 1), acpf.Bus(2, "slack", 0, 0, 0, 1)]
        with self.assertRaises(ValueError):
            acpf.newton_raphson(b, [acpf.Branch(1, 2, 0.01, 0.1)])

    def test_rejects_islanded_bus(self):
        b = [acpf.Bus(i, k, 0, 0, 0, 1) for i, k in ((1, "slack"), (2, "pq"), (3, "pq"))]
        with self.assertRaises(ValueError):
            acpf.newton_raphson(b, [acpf.Branch(1, 2, 0.01, 0.1)])

    def test_rejects_duplicate_and_zero_impedance_branches(self):
        b = [acpf.Bus(1, "slack", 0, 0, 0, 1), acpf.Bus(2, "pq", 0, 0, 0, 1)]
        with self.assertRaises(ValueError):
            acpf.newton_raphson(b, [acpf.Branch(1, 2, 0, 0)])
        with self.assertRaises(ValueError):
            acpf.newton_raphson(b, [acpf.Branch(1, 2, 0.01, 0.1), acpf.Branch(2, 1, 0.01, 0.1)])

    def test_reports_nonconvergence_instead_of_a_number(self):
        b = [acpf.Bus(1, "slack", 0, 0, 0, 1), acpf.Bus(2, "pq", 50, 20, 0, 1)]
        res = acpf.newton_raphson(b, [acpf.Branch(1, 2, 0.01, 0.1)], max_iterations=15)
        self.assertFalse(res["converged"])


class MatchedFeeder(unittest.TestCase):
    def test_no_der_matches_screen_closely(self):
        rows = run.part_b(4, 0, 50, 0.95, 1.05, 12.47)
        self.assertLess(abs(rows[0]["screen_min_v"] - rows[0]["ac_min_v"]), 1e-3)

    def test_thermal_binding_case_agrees_at_12_47_kv(self):
        rows = run.part_b(4, 1200, 10, 0.95, 1.05, 12.47)
        self.assertEqual(run.first_failure(rows, "screen_ok"), 900)
        self.assertEqual(run.first_failure(rows, "ac_ok"), 900)

    def test_voltage_binding_case_shows_screen_error_at_4_16_kv(self):
        rows = run.part_b(4, 1200, 10, 0.95, 1.05, 4.16)
        screen, ac = run.first_failure(rows, "screen_ok"), run.first_failure(rows, "ac_ok")
        self.assertEqual((screen, ac), (720, 760))

    def test_reactive_absorption_moves_the_thermal_limit(self):
        rows = run.part_b(4, 1200, 10, 0.95, 1.05, 12.47, der_kvar_per_kw=-0.3)
        self.assertLess(run.first_failure(rows, "ac_ok"), 900)

    def test_ac_losses_are_positive_and_grow_with_export(self):
        rows = run.part_b(4, 2000, 500, 0.95, 1.05, 12.47)
        losses = [r["ac_losses_kw"] for r in rows]
        self.assertTrue(all(x > 0 for x in losses))
        self.assertGreater(losses[-1], losses[1])


if __name__ == "__main__":
    unittest.main()
