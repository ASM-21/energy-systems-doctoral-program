import itertools
import math
import unittest

from investment_deferral import (DeferralCase, best_threshold, calendar_policy, capital_recovery_factor,
                                 deterministic_plan, lattice_policy, optimal_deferral, policy_cost,
                                 policy_cost_enumerated, simulate_policy, symmetric_case, threshold_policy)


class FinanceTests(unittest.TestCase):
    def test_crf(self):
        self.assertAlmostEqual(capital_recovery_factor(0.07, 40), 0.07 / (1 - 1.07 ** -40))
        self.assertAlmostEqual(capital_recovery_factor(0.0, 4), 0.25)
        with self.assertRaises(ValueError):
            capital_recovery_factor(0.07, 0)

    def test_case_validation(self):
        with self.assertRaises(ValueError):
            DeferralCase(up=0.9, down=1.0)
        with self.assertRaises(ValueError):
            DeferralCase(p_up=1.5)
        with self.assertRaises(ValueError):
            DeferralCase(horizon_years=0)


class LatticeTests(unittest.TestCase):
    def setUp(self):
        self.small = DeferralCase(horizon_years=5, initial_load_mw=50.0)
        self.medium = DeferralCase(horizon_years=10)

    def test_optimum_equals_best_of_all_node_policies(self):
        case = self.small
        nodes = [(t, j) for t in range(case.horizon_years) for j in range(t + 1)]
        best = math.inf
        for choice in itertools.product((False, True), repeat=len(nodes)):
            table = dict(zip(nodes, choice))
            policy = lambda t, load, ups, table=table: table[(t, ups)]
            policy.uses_ups = True
            best = min(best, policy_cost(case, policy))
        self.assertAlmostEqual(optimal_deferral(case)["optimal_expected_cost"], best, places=6)

    def test_recursion_matches_path_enumeration(self):
        case = self.medium
        sol = optimal_deferral(case)
        for policy in (threshold_policy(50), threshold_policy(53.5), calendar_policy(4),
                       lambda t, load: False, lattice_policy(sol)):
            self.assertAlmostEqual(policy_cost(case, policy), policy_cost_enumerated(case, policy), places=4)
        self.assertAlmostEqual(policy_cost(case, lattice_policy(sol)), sol["optimal_expected_cost"], places=6)

    def test_bounds_and_identities(self):
        sol = optimal_deferral(self.medium)
        self.assertLessEqual(sol["optimal_expected_cost"], sol["build_now_cost"] + 1e-9)
        self.assertLessEqual(sol["optimal_expected_cost"], sol["never_build_cost"] + 1e-9)
        self.assertAlmostEqual(sol["value_of_waiting"], sol["build_now_cost"] - sol["optimal_expected_cost"])
        self.assertAlmostEqual(sum(sol["build_probability_by_year"]), sol["probability_built_within_horizon"])
        for trigger in (50, 52, 54, 56):
            self.assertLessEqual(sol["optimal_expected_cost"], policy_cost(self.medium, threshold_policy(trigger)) + 1e-9)

    def test_certainty_has_no_flexibility_value(self):
        case = symmetric_case(0.025, 0.0)
        plan = deterministic_plan(case)
        sol = optimal_deferral(case)
        self.assertAlmostEqual(plan["expected_cost_under_uncertainty"], sol["optimal_expected_cost"], places=6)
        self.assertAlmostEqual(plan["cost_on_expected_path"], sol["optimal_expected_cost"], places=6)

    def test_flexibility_value_nonnegative(self):
        for spread in (0.02, 0.035, 0.06):
            case = symmetric_case(0.025, spread)
            plan = deterministic_plan(case)
            self.assertGreaterEqual(plan["expected_cost_under_uncertainty"] + 1e-9,
                                    optimal_deferral(case)["optimal_expected_cost"])

    def test_corner_cases(self):
        heavy = DeferralCase(initial_load_mw=60.0)
        self.assertTrue(optimal_deferral(heavy)["build_at_year_0"])
        free = DeferralCase(overload_cost_per_mw_year=0.0)
        sol = optimal_deferral(free)
        self.assertEqual(sol["optimal_expected_cost"], 0.0)
        self.assertEqual(sol["probability_built_within_horizon"], 0.0)

    def test_best_threshold(self):
        best = best_threshold(self.medium, [50, 52, 54])
        self.assertIn(best["trigger_mw"], (50.0, 52.0, 54.0))
        self.assertAlmostEqual(best["expected_cost"], policy_cost(self.medium, threshold_policy(best["trigger_mw"])))


class MonteCarloTests(unittest.TestCase):
    def test_seed_reproducibility(self):
        case = DeferralCase(horizon_years=10)
        a = simulate_policy(case, threshold_policy(53), 2_000, seed=7)
        b = simulate_policy(case, threshold_policy(53), 2_000, seed=7)
        c = simulate_policy(case, threshold_policy(53), 2_000, seed=8)
        self.assertEqual(a, b)
        self.assertNotEqual(a["mean_cost"], c["mean_cost"])

    def test_monte_carlo_agrees_with_exact(self):
        case = DeferralCase()
        sol = optimal_deferral(case)
        for policy in (lattice_policy(sol), threshold_policy(50)):
            exact = policy_cost(case, policy)
            mc = simulate_policy(case, policy, 20_000, seed=2603)
            self.assertLess(abs(mc["mean_cost"] - exact), 4 * mc["standard_error"])

    def test_invalid(self):
        with self.assertRaises(ValueError):
            simulate_policy(DeferralCase(), threshold_policy(50), 1, seed=1)
        with self.assertRaises(ValueError):
            policy_cost_enumerated(DeferralCase(horizon_years=19), threshold_policy(50))


if __name__ == "__main__":
    unittest.main()
