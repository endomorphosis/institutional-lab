import copy
import json
import os
from pathlib import Path
import tempfile
import unittest

from empirical.nhs_rtt_scope_shift.replay import HERE, break_even, extract, pinned, render, table1_row


class NhsRttScopeShiftTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pins = json.loads((HERE / "sources.json").read_text())
        cls.result = json.loads((HERE / "report.json").read_text())

    def test_exact_frozen_records_replay(self):
        self.assertEqual(render(self.result["source"], self.pins), self.result)

    def test_break_even_across_each_opening(self):
        v = self.result["comparisons"]
        self.assertEqual({k: tuple(x[n] for n in ("minimum_omitted_stock_delta_to_increase",
                                                   "omitted_stock_delta_to_tie", "published_change")) for k, x in v.items()}, {
            "jan_to_feb": (36199, 36198, -36198), "feb_to_mar": (917, 916, -916),
            "jan_to_mar": (37115, 37114, -37114),
        })
        for i in range(1, 21):
            with self.subTest(decline=i):
                v = break_even(44, 44 - i)
                self.assertEqual(-i + v["omitted_stock_delta_to_tie"], 0)
                self.assertEqual(-i + v["minimum_omitted_stock_delta_to_increase"], 1)

    def test_february_stress_is_not_a_measured_interval(self):
        a = self.result["feb_assumed_addback_stress"]
        self.assertEqual(self.result["feb_point_scenario_change"], -198)
        self.assertEqual(a["inputs"], [35500, 36500])
        self.assertEqual(a["change_interval"], [-698, 302])
        self.assertFalse(a["statistical_interval"])

    def test_tail_without_addback_remains_unknown(self):
        v = self.result["feb_tail_point_scenarios"]
        self.assertEqual({k: val["illustrative_change"] for k, val in v.items()},
                         {"52": -11944, "65": -14709, "78": -2644, "104": None})
        self.assertEqual(v["104"]["published_change"], -124)

    def test_group_changes_and_weekly_populations_stay_distinct(self):
        w = self.result["source"]["weekly_management"]
        self.assertEqual((w["total"], w["acute_trust"], w["community_trust"]), (42990, 36780, 6210))
        self.assertTrue(w["includes_estimates"])
        self.assertFalse(w["used_as_actual_month_end_exclusion"])
        self.assertEqual(self.result["feb_published_change_outside_named_groups"], 12308)

    def test_inconsistent_scope_totals_refused(self):
        s = copy.deepcopy(self.result["source"])
        s["notice_scope"]["feb_two_group_reported_changes"]["Total of above categories"]["52"] -= 1
        with self.assertRaisesRegex(ValueError, "does not add up"):
            render(s, self.pins)
        s = copy.deepcopy(self.result["source"])
        s["published"]["2024-02"]["other_groups"]["Other - Other Services"] += 1
        with self.assertRaisesRegex(ValueError, "does not match"):
            render(s, self.pins)

    def test_format_ambiguity_and_non_declines_fail(self):
        row = "Total   10  50.0%  1  2\n"
        self.assertEqual(table1_row(row, "Total"), (10, "50.0"))
        with self.assertRaisesRegex(ValueError, "one pinned source match"):
            table1_row(row + row, "Total")
        for a,b in ((1,1), (0,1), (-1,-2), (True,0)):
            with self.subTest(pair=(a,b)), self.assertRaises(ValueError):
                break_even(a,b)

    def test_pins_reject_same_length_different_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            p = self.pins["weekly_management"]
            (base / p["local_name"]).write_bytes(b"X" * p["bytes"])
            with self.assertRaisesRegex(ValueError, "source mismatch"):
                pinned(base, p)

    @unittest.skipUnless(os.environ.get("NHS_RTT_SCOPE_SHIFT_SOURCE_DIR"), "optional pinned NHS sources")
    def test_all_four_raw_source_pins(self):
        data = extract(Path(os.environ["NHS_RTT_SCOPE_SHIFT_SOURCE_DIR"]), self.pins)
        self.assertEqual(data, self.result["source"])
        self.assertEqual(render(data, self.pins), self.result)
