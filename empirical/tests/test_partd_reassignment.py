import copy
import json
import os
from pathlib import Path
import tempfile
import unittest

from empirical.partd_reassignment.replay import HERE, extract, overlap_band, render, route, table


class PartdReassignmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((HERE / "report.json").read_text())
        cls.pin = json.loads((HERE / "source.json").read_text())
        cls.source = cls.report["source"]

    def test_exact_frozen_replay(self):
        actual = json.dumps(render(self.source, self.pin), indent=2, sort_keys=True) + "\n"
        self.assertEqual(actual, (HERE / "report.json").read_text())

    def test_january_partition_and_rounding(self):
        a = self.report["january_derived"]
        self.assertEqual(a["active_to_total_switch_coefficient_ratio"], "1/40")
        self.assertEqual(a["passive_to_total_switch_coefficient_ratio"], "39/40")
        self.assertEqual(a["active_ratio_closure_nearest_rounding_and_exact_additivity"], ["47/1920", "49/1920"])
        self.assertFalse(a["rounding_band_is_confidence_interval"])
        self.assertEqual(a["active_nonbenchmark_switch_coefficient_milli_difference"], 4)

    def test_december_not_an_active_switch_partition(self):
        v = self.source["table_5"]["outcomes_milli"]
        self.assertEqual((v["changed_plan"]["panel_a_estimate"], v["made_active_choice"]["panel_a_estimate"]),
                         (955, 50))
        self.assertEqual((v["changed_plan"]["panel_b_worst_fit_interaction"],
                          v["made_active_choice"]["panel_b_worst_fit_interaction"]), (2, 15))
        self.assertEqual(self.report["december_panel_b_worst_fit_point_sums_milli"],
                         {"changed_plan": 957, "made_active_choice": 62})

    def test_exact_sharp_band_exhaustively(self):
        for m in range(13):
            for a in range(m + 1):
                for e in range(m + 1):
                    attainable = []
                    for x in range(m + 1):
                        cells = (x, a - x, e - x, m - a - e + x)
                        if min(cells) >= 0:
                            attainable.append(x)
                            self.assertEqual(sum(cells), m)
                    lo, hi = overlap_band(m, a, e)
                    self.assertEqual(attainable, list(range(lo, hi + 1)))

    def test_ownership_witnesses_keep_active_and_passive_totals(self):
        p = self.report["synthetic_projection"]
        for key in ("all_internal", "all_external", "mid_active_internal", "mid_active_external"):
            v = p[key]
            self.assertEqual(v["stay_in_original_plan"], 40)
            self.assertEqual(v["active_same_owner_new_plan"] + v["active_other_owner_new_plan"], 24)
            self.assertEqual(v["passive_same_owner_new_plan"] + v["passive_other_owner_new_plan"], 936)
        self.assertEqual([p[key]["other_owner_moves"] for key in
                          ("all_internal", "all_external", "mid_active_internal", "mid_active_external")],
                         [0, 960, 480, 480])
        self.assertEqual([p[key]["active_other_owner_new_plan"] for key in
                          ("mid_active_internal", "mid_active_external")], [0, 24])

    def test_reject_infeasible_inputs(self):
        for args in ((1000, 960, 24, 480, 25), (1000, 960, 24, 950, 13),
                     (1000, 960, 24, 961, 0), (950, 960, 24, 0, 0), (1000, 960, True, 0, 0)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                route(*args)
        c = copy.deepcopy(self.source)
        c["table_2"]["outcomes_milli"]["passive_reassignment"]["estimate"] -= 1
        with self.assertRaisesRegex(ValueError, "partition"):
            render(c, self.pin)

    def test_reject_wrong_page_and_repacked_source(self):
        with self.assertRaisesRegex(ValueError, "wrong Table"):
            table("Table 5: Difference-in-Difference \n40", 5)
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "replacement.pdf"
            p.write_bytes(b"X" * self.pin["bytes"])
            with self.assertRaisesRegex(ValueError, "source mismatch"):
                extract(p, self.pin)

    @unittest.skipUnless(os.environ.get("PARTD_REASSIGNMENT_PDF"), "optional pinned author PDF")
    def test_original_pdf_both_table_pages(self):
        self.assertEqual(extract(Path(os.environ["PARTD_REASSIGNMENT_PDF"]), self.pin), self.source)
