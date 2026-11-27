"""Exhaustive small-population oracle for the workload experiment."""

from fractions import Fraction as F
from itertools import combinations
import unittest

from validation.audit_workload_budget.assay import moments, report, roster, simulate


class TestAuditWorkloadBudget(unittest.TestCase):
    def test_exact_moments_and_extrema_by_enumeration(self):
        for pool in ([1], [1, 1, 1], [1, 2, 4, 7], [2, 5, 5, 9, 12]):
            for k in range(len(pool)+1):
                for setup in (0, 11):
                    costs = [sum(part)+setup*k for part in combinations(pool, k)]
                    mean = F(sum(costs), len(costs))
                    self.assertEqual(moments(pool, k, setup), {
                        "expected_total_cost": mean,
                        "variance_total_cost": sum((cost-mean)**2 for cost in costs)/len(costs),
                        "least_possible_total_cost": min(costs),
                        "greatest_possible_total_cost": max(costs),
                    })

    def test_seeded_fixed_draws_match_homogeneous_ledger(self):
        r = simulate([2, 2, 2, 2], 3, 5, (20, 21, 22), trials=100, seed=17)
        self.assertEqual([x["simulated_draws_fitting_budget"] for x in r["budget_checks"]],
                         [0, 100, 100])
        self.assertEqual(r["simulated_mean_total_cost"], 21)

    def test_pinned_workload_and_budget_ranking(self):
        r = report()
        self.assertEqual((r["observed_roster_size"], r["observed_comparison_rows"]), (5553, 191363))
        e = r["fixed_random_draw_experiment"]
        m = e["synthetic_moments_and_support"]
        self.assertEqual(m["expected_total_cost"], F(24689300, 5553))
        self.assertEqual(m["least_possible_total_cost"], 1120)
        self.assertEqual(m["greatest_possible_total_cost"], 5809)
        lo, mid, hi = e["budget_checks"]
        self.assertFalse(lo["mean_only_proxy_fits_budget"])
        self.assertTrue(mid["mean_only_proxy_fits_budget"])
        self.assertLess(0, mid["simulated_draws_fitting_budget"])
        self.assertLess(mid["simulated_draws_fitting_budget"], e["trials"])
        self.assertLess(lo["simulated_draws_fitting_budget"], mid["simulated_draws_fitting_budget"])
        self.assertLess(mid["simulated_draws_fitting_budget"], hi["simulated_draws_fitting_budget"])

    def test_invalid_count_rejected(self):
        for values in (([], 0, 0), ([1], True, 1), ([1], 2, 0), ([False], 1, 1), ([1], 1, -1)):
            with self.subTest(values=values), self.assertRaises(ValueError):
                moments(*values)
        with self.assertRaises(ValueError):
            roster({"cards_by_number_of_comparison_rows": {"2": 1},
                    "distinct_county_card_keys": 1, "comparison_rows": 3})
