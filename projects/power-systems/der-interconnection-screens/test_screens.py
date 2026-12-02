import csv
import math
import tempfile
import unittest
from pathlib import Path

import numpy as np

import run
import screens as S

INPUTS = S.load_inputs()
SQ3 = math.sqrt(3)


def ohms_source(kv: float, ka: float = 10.0, xr: float = 10.0) -> complex:
    mag = kv / (SQ3 * ka)  # ohm
    r = mag / math.sqrt(1 + xr ** 2)
    return complex(r, r * xr)


class FaultContribution(unittest.TestCase):
    def test_source_reproduces_available_fault_current(self):
        for kv in (12.47, 4.16):
            r = S.fault_study(kv, INPUTS)
            self.assertAlmostEqual(r["buses"][0]["fault_ka_no_der"], 10.0, places=9)

    def test_bus2_fault_matches_hand_calculation_in_ohms(self):
        # I = (V_LL / sqrt 3) / |Z_s + z_12|, all in ohms and kV.
        kv = 12.47
        expected = kv / SQ3 / abs(ohms_source(kv) + complex(0.70, 0.45))
        got = next(b for b in S.fault_study(kv, INPUTS)["buses"] if b["bus"] == 2)["fault_ka_no_der"]
        self.assertAlmostEqual(got, expected, places=9)
        self.assertAlmostEqual(got, 5.148, places=3)

    def test_bus4_fault_matches_hand_calculation(self):
        kv = 4.16
        z = ohms_source(kv) + complex(0.70, 0.45) + complex(1.20, 0.65)
        got = next(b for b in S.fault_study(kv, INPUTS)["buses"] if b["bus"] == 4)["fault_ka_no_der"]
        self.assertAlmostEqual(got, kv / SQ3 / abs(z), places=9)

    def test_inverter_at_pcc_adds_its_multiple_of_rated_current(self):
        kv, kva = 12.47, 1000.0
        i_rated = kva / (SQ3 * kv) / 1000  # kA
        r = S.fault_study(kv, INPUTS, kva, "inverter")
        pcc = next(b for b in r["buses"] if b["bus"] == 4)
        self.assertAlmostEqual(pcc["der_terminal_ka"], 1.2 * i_rated, places=12)
        # Worst-case angle: arithmetic addition at the PCC.
        self.assertAlmostEqual(pcc["fault_ka_with_der"] - pcc["fault_ka_no_der"], 1.2 * i_rated, places=9)
        self.assertAlmostEqual(r["pcc_contribution_ratio"], 1.2 * i_rated / pcc["fault_ka_no_der"], places=12)

    def test_lower_inverter_multiple_scales_linearly(self):
        r11 = S.fault_study(12.47, INPUTS, 1000, "inverter", fault_multiple=1.1)
        r12 = S.fault_study(12.47, INPUTS, 1000, "inverter", fault_multiple=1.2)
        self.assertAlmostEqual(r11["pcc_contribution_ratio"] / r12["pcc_contribution_ratio"], 1.1 / 1.2, places=12)

    def test_synchronous_at_pcc_contributes_rated_over_xdpp(self):
        kv, kva = 4.16, 500.0
        i_rated = kva / (SQ3 * kv) / 1000
        r = S.fault_study(kv, INPUTS, kva, "synchronous")
        pcc = next(b for b in r["buses"] if b["bus"] == 4)
        # Bolted fault at the machine terminal: I = E / X''_d in machine per unit.
        self.assertAlmostEqual(pcc["der_terminal_ka"], i_rated / 0.20, places=12)
        self.assertGreater(pcc["der_terminal_ka"], 1.2 * i_rated)

    def test_bolted_fault_at_bus2_isolates_breaker_from_inverter(self):
        r = S.fault_study(12.47, INPUTS, 1000, "inverter")
        bkr = next(d for d in r["devices"] if d["name"] == "SUB-BKR")
        self.assertAlmostEqual(bkr["change_pct_by_fault"][2], 0.0, places=9)

    def test_sibling_lateral_fault_shows_desensitization_and_backfeed(self):
        for tech in ("inverter", "synchronous"):
            r = S.fault_study(4.16, INPUTS, 500, tech)
            dev = {d["name"]: d for d in r["devices"]}
            self.assertLess(dev["SUB-BKR"]["change_pct_by_fault"][3], 0)  # breaker sees less
            self.assertGreater(dev["F3"]["max_change_pct"], 0)  # faulted lateral fuse sees more
            self.assertGreater(dev["F4"]["reverse_ka"], 0)  # DER lateral fuse back-feeds
            self.assertAlmostEqual(dev["F3"]["reverse_ka"], 0.0, places=12)  # load-only lateral
            self.assertTrue(all(d["duty_ok"] for d in r["devices"]))

    def test_closed_form_limit_sits_on_threshold(self):
        for kv in (12.47, 4.16):
            for tech in ("inverter", "synchronous"):
                lim = S.max_kva_passing_fault_screen(kv, INPUTS, tech)
                at = S.fault_study(kv, INPUTS, lim, tech)
                self.assertAlmostEqual(at["pcc_contribution_ratio"], 0.10, places=9)
                self.assertTrue(at["passes_fault_screen"])
                self.assertFalse(S.fault_study(kv, INPUTS, lim * 1.01, tech)["passes_fault_screen"])

    def test_documented_limits(self):
        self.assertAlmostEqual(S.max_kva_passing_fault_screen(12.47, INPUTS, "inverter"), 4834, delta=1)
        self.assertAlmostEqual(S.max_kva_passing_fault_screen(12.47, INPUTS, "synchronous"), 1160, delta=1)
        self.assertAlmostEqual(S.max_kva_passing_fault_screen(4.16, INPUTS, "inverter"), 615, delta=1)
        self.assertAlmostEqual(S.max_kva_passing_fault_screen(4.16, INPUTS, "synchronous"), 148, delta=1)

    def test_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            S.fault_study(12.47, INPUTS, -1)
        with self.assertRaises(ValueError):
            S.fault_study(12.47, INPUTS, 100, "wind")
        with self.assertRaises(ValueError):
            S.fault_study(12.47, INPUTS, 100, der_bus=9)
        with self.assertRaises(ValueError):
            S.source_impedance_pu(0, 10, 12.47)


class RapidVoltageChange(unittest.TestCase):
    def test_no_der_means_no_step(self):
        r = S.rapid_voltage_change(0.0, 4.16, INPUTS)
        self.assertAlmostEqual(r["rvc_pct"], 0.0, places=12)

    def test_small_der_step_matches_linear_estimate(self):
        # dV ~ R_path * P / V^2 with R_path from the source EMF to bus 4.
        kv, kw = 4.16, 50.0
        zb = kv ** 2 / 1.0
        r_path = (ohms_source(kv).real + 0.70 + 1.20) / zb
        x_path = (ohms_source(kv).imag + 0.45 + 0.65) / zb
        est = 100 * (r_path * kw / 1000)
        got = S.rapid_voltage_change(kw, kv, INPUTS, load_scale=0.25)["rvc_pct"]
        self.assertAlmostEqual(got, est, delta=0.05 * est)
        self.assertGreater(r_path / x_path, 1.0)  # resistive path: P dominates the step

    def test_volt_var_absorption_shrinks_the_step(self):
        u = S.rapid_voltage_change(700, 4.16, INPUTS, "unity", 0.25)
        v = S.rapid_voltage_change(700, 4.16, INPUTS, "volt_var", 0.25)
        self.assertLess(v["der_kvar"], 0)
        self.assertLess(v["rvc_pct"], u["rvc_pct"])
        self.assertAlmostEqual(u["rvc_pct"], 7.23, delta=0.01)
        self.assertAlmostEqual(v["rvc_pct"], 5.90, delta=0.01)

    def test_limits_are_applied(self):
        r = S.rapid_voltage_change(300, 4.16, INPUTS, load_scale=0.25)
        self.assertFalse(r["passes"])  # 3.25% > 3%
        self.assertTrue(r["passes_alternate"])  # < 5%


class PenetrationAndReverseFlow(unittest.TestCase):
    def test_rule_arithmetic(self):
        r = S.penetration_screens(80, 400, 100)
        self.assertAlmostEqual(r["peak_limit_kw"], 60)
        self.assertAlmostEqual(r["minimum_limit_kw"], 100)
        self.assertFalse(r["passes_peak_screen"])
        self.assertTrue(r["passes_minimum_screen"])

    def test_rule_rejects_bad_inputs(self):
        with self.assertRaises(ValueError):
            S.penetration_screens(10, 100, 200)
        with self.assertRaises(ValueError):
            S.penetration_screens(-1, 100, 20)

    def test_peak_load_comes_from_feeder_data(self):
        self.assertEqual(S.peak_load_kw(), 400.0)

    def test_reverse_flow_onset_is_minimum_load_plus_losses(self):
        for kv in (12.47, 4.16):
            onset = S.reverse_flow_onset_kw(kv, INPUTS, 0.25)
            self.assertGreater(onset, 100.0)
            self.assertLess(onset, 101.0)
            just_above = S.snapshot(onset + 1, kv, INPUTS, load_scale=0.25)
            self.assertLess(just_above["substation_p_kw"], 0)

    def test_fifteen_percent_rule_misses_reverse_flow_on_light_feeders(self):
        onset = S.reverse_flow_onset_kw(12.47, INPUTS, 0.10)
        self.assertLess(onset, 0.15 * 400)

    def test_fifteen_percent_rule_is_conservative_when_minimum_load_exceeds_it(self):
        # 15% of peak (60 kW) sits below minimum load whenever minimum load is
        # above 15% of peak, so the rule then admits no reverse flow.
        onset = S.reverse_flow_onset_kw(4.16, INPUTS, 0.25)
        self.assertGreater(onset, 0.15 * 400)
        self.assertGreater(onset, S.penetration_screens(0, 400, 100)["minimum_limit_kw"])


class VoltVar(unittest.TestCase):
    CURVE = INPUTS["volt_var_category_b"]

    def test_category_b_points_by_hand(self):
        s = 100.0
        for v, q in [(0.92, 44.0), (0.95, 22.0), (0.98, 0.0), (1.00, 0.0), (1.02, 0.0),
                     (1.05, -22.0), (1.08, -44.0), (1.15, -44.0), (0.80, 44.0)]:
            self.assertAlmostEqual(S.volt_var_q(v, self.CURVE, s), q, places=9, msg=f"V={v}")

    def test_curve_rejects_non_monotone_points(self):
        with self.assertRaises(ValueError):
            S.volt_var_q(1.0, {"v_pu": [0.9, 1.1, 1.0, 1.2], "q_fraction_of_kva": [1, 0, 0, -1]}, 1)

    def test_fixed_point_matches_closed_form_on_linear_network(self):
        # V(q) = V0 + X q in the curve's absorbing segment Q = -a (V - 1.02):
        # q* = -a (V0 - 1.02) / (1 + a X).
        s, v0, x = 100.0, 1.05, 2e-4
        a = 0.44 * s / 0.06
        res = S.fixed_point(lambda q: S.volt_var_q(v0 + x * q, self.CURVE, s), damping=1.0, tol=1e-10)
        self.assertTrue(res["converged"])
        self.assertAlmostEqual(res["q"], -a * (v0 - 1.02) / (1 + a * x), places=8)

    def test_damping_rescues_a_high_gain_loop(self):
        # Loop gain a X = 3: plain substitution bounces between the curve limits.
        s, v0 = 100.0, 1.05
        a = 0.44 * s / 0.06
        x = 3.0 / a
        g = lambda q: S.volt_var_q(v0 + x * q, self.CURVE, s)
        self.assertFalse(S.fixed_point(g, damping=1.0, max_iterations=200)["converged"])
        damped = S.fixed_point(g, damping=0.25, tol=1e-9)
        self.assertTrue(damped["converged"])
        self.assertAlmostEqual(damped["q"], -a * (v0 - 1.02) / (1 + 3.0), places=6)

    def test_ac_solution_is_self_consistent(self):
        r = S.snapshot(700, 4.16, INPUTS, "volt_var", load_scale=0.25)
        q_curve = S.volt_var_q(r["vm"][4], self.CURVE, 1.1 * 700)
        self.assertTrue(r["outer_converged"])
        self.assertAlmostEqual(r["der_kvar"], q_curve, delta=1e-3)

    def test_loop_gain_matches_hand_estimate_and_observed_rate(self):
        # k = (slope of curve) * dV/dQ, and dV/dQ at bus 4 is close to the
        # per-unit path reactance from the regulated bus 1: (0.45 + 0.65) / Z_b.
        g = S.volt_var_loop_gain(700, 4.16, INPUTS, load_scale=0.25, damping=0.5)
        x_path = (0.45 + 0.65) / 4.16 ** 2
        slope = 0.44 * (1.1 * 0.7) / 0.06  # pu Q per pu V on the 1 MVA base
        self.assertAlmostEqual(g["loop_gain"], slope * x_path, delta=0.01 * slope * x_path)
        observed = g["history"][-1] / g["history"][-2]
        self.assertAlmostEqual(observed, g["predicted_rate"], delta=1e-3)
        self.assertLess(g["loop_gain"], 2 / 0.5 - 1)  # inside the damped stability bound

    def test_loop_gain_is_zero_in_the_deadband(self):
        g = S.volt_var_loop_gain(500, 12.47, INPUTS)
        self.assertEqual(g["loop_gain"], 0.0)
        self.assertEqual(g["der_kvar"], 0.0)

    def test_inside_deadband_volt_var_equals_unity(self):
        u = S.snapshot(500, 12.47, INPUTS, "unity")
        v = S.snapshot(500, 12.47, INPUTS, "volt_var")
        self.assertEqual(v["der_kvar"], 0.0)
        self.assertAlmostEqual(u["max_v"], v["max_v"], places=12)


class HostingCapacity(unittest.TestCase):
    def test_unity_matches_ac_lab_at_peak_load(self):
        # ac-power-flow-newton reports first violations at 900 kW (12.47 kV)
        # and 760 kW (4.16 kV); last passing levels on a 10 kW grid are 10 lower.
        self.assertEqual(S.hosting_capacity(12.47, INPUTS, "unity")["steady_state"], 890)
        self.assertEqual(S.hosting_capacity(4.16, INPUTS, "unity")["voltage"], 750)

    def test_volt_var_recovers_voltage_limited_capacity_only(self):
        u = S.hosting_capacity(4.16, INPUTS, "unity", 0.25)
        v = S.hosting_capacity(4.16, INPUTS, "volt_var", 0.25)
        self.assertEqual((u["steady_state"], v["steady_state"]), (540, 650))
        self.assertLess(v["thermal"], u["thermal"])  # absorbed vars add MVA
        self.assertEqual(u["rvc"], 270)  # RVC binds before steady-state voltage
        u12 = S.hosting_capacity(12.47, INPUTS, "unity", 0.25)
        v12 = S.hosting_capacity(12.47, INPUTS, "volt_var", 0.25)
        self.assertEqual(u12["steady_state"], v12["steady_state"])  # thermal-limited


class RunScript(unittest.TestCase):
    def test_run_writes_all_tables(self):
        with tempfile.TemporaryDirectory() as tmp:
            run.main(["--output-dir", tmp, "--bases-kv", "4.16", "--step-kw", "50"])
            names = sorted(p.name for p in Path(tmp).glob("*.csv"))
            self.assertEqual(len(names), 4)
            with (Path(tmp) / "screen1_fault_contribution.csv").open() as fh:
                rows = list(csv.DictReader(fh))
            self.assertEqual(len(rows), 2)


if __name__ == "__main__":
    unittest.main()
