from fractions import Fraction as F
import json
import unittest

from empirical.succession.ruler_overlap import evaluate, overlap
from empirical.succession.ruler_records import load_extract, ROOT


class RulerOverlapTests(unittest.TestCase):
    def test_reproduce_report_and_compare_support(self):
        actual = json.loads(json.dumps(evaluate(load_extract()), default=str))
        path = ROOT.parent / "succession_ruler_overlap" / "report.json"
        self.assertEqual(actual, json.loads(path.read_text()))
        variants = actual["variants"]
        self.assertEqual(variants["by_polity"]["shared_counts_label_0_1"], [266, 124])
        most_local = variants["by_polity_x_25_calendar_year_bins"]
        self.assertEqual(most_local["shared_counts_label_0_1"], [8, 3])
        leaves = most_local["leave_one_shared_polity_out"].values()
        self.assertEqual(min(F(v["authors_deposition"][0]) for v in leaves), -F(1,4))

    def test_no_common_support_is_not_zero_difference(self):
        rows = (r for r in load_extract() if r.initial_primogeniture)
        res = overlap(rows, None)
        self.assertEqual(res["shared_strata"], 0)
        self.assertTrue(all(x is None for x in res["weighted_label_0_minus_1"].values()))
        for wrong in (0, -5, False):
            with self.assertRaises(ValueError):
                overlap((), wrong)
