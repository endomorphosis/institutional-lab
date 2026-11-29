from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

from validation.audit_budget_partial_identification import assay


class AuditBudgetPartialIdentificationTests(unittest.TestCase):
    def test_unknown_pair_support_has_sharp_weighted_endpoints(self):
        observed = F(-3, 5)
        masses = [2, 5]
        pairs = [-1, 0, 1]
        completions = [(observed + sum(w*d for w, d in zip(masses, a, strict=True)))/10
                       for a in product(pairs, repeat=len(masses))]
        self.assertEqual(assay.bounds(10, 3, observed)["bounds"],
                         [min(completions), max(completions)])

    def test_observation_bounds_check_strict_sign_and_invalid_inputs(self):
        self.assertEqual(assay.bounds(10, 8, 2)["sign"], "not_strictly_identified")
        self.assertEqual(assay.bounds(10, 8, 3)["sign"], "strictly_positive")
        self.assertEqual(assay.bounds(10, 8, -3)["sign"], "strictly_negative")
        self.assertEqual(assay.bounds(10, 10, 0)["sign"], "zero")
        for values in ((0, 0, 0), (1, 2, 0), (5, 1, 2), (5, 1, -2)):
            with self.assertRaises(ValueError):
                assay.bounds(*values)

    def test_same_target_linking_tightens_and_missing_support_still_straddles(self):
        row = assay.report()["budgets"][0]
        a = row["anonymous_occurrences"]
        b = row["linked_occurrences"]
        self.assertEqual(a["total"], b["total"])
        self.assertEqual(a["oracle_difference"], b["oracle_difference"])
        self.assertLess(a["bounds"][0], b["bounds"][0])
        self.assertGreater(a["bounds"][1], b["bounds"][1])
        self.assertLess(b["bounds"][0], 0)
        self.assertGreater(b["bounds"][1], 0)

    def test_pinned_report_replay_and_full_support_point_identification(self):
        archived = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual(json.loads(json.dumps(assay.report(), default=str)), archived)
        for row in archived["budgets"]:
            for name in ("linked_occurrences", "stable_roster"):
                c = row[name]
                if c["unidentified"] == 0:
                    self.assertEqual(c["bounds"], [c["oracle_difference"]]*2)
