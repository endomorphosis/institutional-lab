import copy
import json
import unittest

from validation.regime_exit_levels.assay import SOURCE, analyze
from validation.regime_exit_levels.independent_review import review


class RegimeExitLevelsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = json.loads(SOURCE.read_text())
        cls.output = analyze(cls.source)

    def test_levels_and_reconciliation(self):
        expected = {
            "neo_monarchy": (6529, 6539, 10, "5/24"),
            "resident_vote": (6795, 6342, -453, "-151/16"),
            "hereditary": (6476, 6384, -92, "-23/12"),
            "all_sites": (19800, 19265, -535, "-535/48"),
        }
        by_scope = self.output["summary"]["pooled"]["founder_meals"]
        for role, values in expected.items():
            self.assertEqual(tuple(by_scope[role][k] for k in
                                   ("off_total", "on_total", "change_total", "change_mean")),
                             values)
        self.assertEqual(by_scope["all_sites"]["negative"], 34)

    def test_order_and_independent_sql(self):
        permuted = copy.deepcopy(self.source)
        for b in permuted["blocks"]:
            b["cells"].reverse()
        self.assertEqual(analyze(permuted), self.output)
        self.assertEqual(review(self.source, self.output), 576)

    def test_reject_invalid_pair_or_prior(self):
        for defect in ("missing_cell", "mismatched_opening", "wrong_role",
                       "wrong_denominator", "prior_gap"):
            with self.subTest(defect=defect):
                r = copy.deepcopy(self.source)
                c = r["blocks"][0]["cells"]
                if defect == "missing_cell":
                    c.pop()
                elif defect == "mismatched_opening":
                    c[0]["opening_sha256"] = "different"
                elif defect == "wrong_role":
                    c[0]["sites"][0]["initial_regime"] = c[0]["sites"][1]["initial_regime"]
                elif defect == "wrong_denominator":
                    c[0]["sites"][0]["founders"] -= 1
                else:
                    r["summary"]["pooled"]["founder_meals"]["interaction"]["exact_mean"] = "0"
                with self.assertRaises(ValueError):
                    analyze(r)
