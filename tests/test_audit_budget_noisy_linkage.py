from fractions import Fraction as F
from itertools import combinations
import json
import unittest

from validation.audit_budget_noisy_linkage import assay


class AuditLinkageStressTests(unittest.TestCase):
    def test_sharp_endpoints_match_enumeration(self):
        groups = [(10, F(19, 100)), (7, F(-81, 100)), (2, F(19, 100))]
        fixed_direct = F(1, 5)
        missing, total = 4, 25
        mass = fixed_direct + sum(n * d for n, d in groups)
        interval = assay.stress(total, missing, mass, groups)
        for k in range(len(groups)+2):
            lower, upper = [], []
            for j in range(min(k, len(groups)) + 1):
                for lost in combinations(range(len(groups)), j):
                    unknown = missing + sum(groups[i][0] for i in lost)
                    known = fixed_direct + sum(n*d for i, (n, d) in enumerate(groups) if i not in lost)
                    lower.append((known-unknown)/total)
                    upper.append((known+unknown)/total)
            self.assertEqual(interval(k), [min(lower), max(upper)])

    def test_validation_and_no_carried_links(self):
        with self.assertRaises(ValueError):
            assay.stress(3, 1, F(1), [(3, F(0))])
        with self.assertRaises(ValueError):
            assay.stress(3, 1, F(0), [(2, F(1))])
        fixed = assay.stress(3, 1, F(0), [])
        self.assertEqual(fixed(999), [F(-1, 3), F(1, 3)])
        with self.assertRaises(ValueError):
            fixed(-1)

    def test_report_is_pinned_and_intervals_expand(self):
        checked = assay.LINKED.parents[1] / "audit_budget_noisy_linkage" / "report.json"
        self.assertEqual(json.loads(json.dumps(assay.report(), default=str)),
                         json.loads(checked.read_text()))
        rows = json.loads(checked.read_text())["budgets"]
        for row in rows:
            by_k = row["bounds_by_k"]
            stop = row["first_k_without_positive_guarantee"]
            for prev, curr in zip(by_k, by_k[1:]):
                self.assertLessEqual(F(curr["bounds"][0]), F(prev["bounds"][0]))
                self.assertGreaterEqual(F(curr["bounds"][1]), F(prev["bounds"][1]))
            for item in by_k:
                self.assertEqual(F(item["bounds"][0]) > 0, stop is None or item["k"] < stop)
