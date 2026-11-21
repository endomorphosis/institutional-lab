import json
import unittest

from empirical.succession.child_support import ROOT, evaluate, load
from empirical.succession.natural_ends import load as terminal
from empirical.succession.ruler_records import load_extract


class ChildSupportTests(unittest.TestCase):
    def test_published_result_and_thresholds(self):
        result = evaluate(load(), terminal(), load_extract())
        self.assertEqual(result, json.loads((ROOT / "report.json").read_text()))
        pooled = result["pooled"]
        self.assertEqual(pooled["close_family_but_no_recorded_living_child"], 76)
        self.assertEqual([x["possible_recorded_adult_child"] for x in
                          pooled["by_minimum_birth_year_difference"].values()], [220, 210, 200])
        self.assertEqual(pooled["by_minimum_birth_year_difference"]["18"]["also_coded_close_family"], 189)

    def test_rejects_duplicate_or_missing_reign(self):
        rows = load()
        for bad in (rows[1:], rows + rows[:1]):
            with self.assertRaisesRegex(ValueError, "every natural-death"):
                evaluate(bad, terminal(), load_extract())
