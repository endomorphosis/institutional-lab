from fractions import Fraction as F
from itertools import combinations, permutations
import json
from pathlib import Path
import unittest

from validation.audit_budget_reserved_quota import assay


class AuditQuotaTests(unittest.TestCase):
    def test_reserve_is_permutation_invariant_and_maximal(self):
        costs = [8, 2, 11, 2]
        for cap in range(25):
            want = max(k for k in range(5)
                       if all(sum(s) <= cap for s in combinations(costs, k)))
            for order in set(permutations(costs)):
                self.assertEqual(assay.reserve(order, cap), want)
        for costs, cap in [([0], 7), ([1], -1), ([1], False)]:
            with self.assertRaises(ValueError):
                assay.reserve(costs, cap)

    def test_exact_design_mean_and_variance_under_all_orders(self):
        values = [1, 0, 0, 1, 0]
        for k in range(1, 6):
            means = [F(sum(values[i] for i in p[:k]), k) for p in permutations(range(5))]
            mu = F(2, 5)
            self.assertEqual(sum(means)/len(means), mu)
            self.assertEqual(sum((y-mu)**2 for y in means)/len(means),
                             assay.heavy_mean_variance(5, 2, k))
        self.assertEqual(assay.heavy_mean_variance(1, 1, 1), 0)

    def test_pinned_replay_and_work_guarantee(self):
        archived = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual(json.loads(json.dumps(assay.report(), default=str)), archived)
        for row in archived["budgets"]:
            self.assertGreaterEqual(row["quota_range"][0], 1)
            self.assertLessEqual(row["max_realized_work"], row["budget"])
            self.assertLessEqual(row["completed_occurrences"], row["prefix_completed_occurrences"])
