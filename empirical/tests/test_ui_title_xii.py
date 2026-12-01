"""Replay the pinned DOL summary and test the separate exact debt example."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from empirical.ui_title_xii import freeze, replay


RAW = replay.OBS.read_bytes()


class UiTitleXiiTest(unittest.TestCase):
    def test_endpoint_screen_retains_all_jurisdictions_and_exception(self):
        r = replay.build(RAW)
        self.assertEqual((r["jurisdictions"], len(r["positive_peak_jurisdictions"]),
                          len(r["positive_jan1_jurisdictions"])), (53, 22, 18))
        self.assertEqual(r["missed_by_jan1"], ["DELAWARE", "GEORGIA", "INDIANA", "VIRGINIA"])
        self.assertEqual(r["missed_share_of_positive_peaks"], "2/11")
        self.assertEqual(r["jan1_larger_than_printed_month_end_peak"], {"NEW YORK": 1})

    def test_aligned_peak_is_not_gross_or_endpoint(self):
        r = replay.build(RAW)["missed_group"]
        self.assertEqual(r["aligned_peak_date"], "2020-11-30")
        self.assertEqual(r["aggregate_observed_peak_when_aligned"], 1011878369)
        self.assertEqual(r["gross_advances"], 1349817743)
        self.assertEqual(r["outstanding_jan1"], 0)
        rows = list(r["details"].values())
        rows[0] = dict(rows[0], date_of_peak="2020-10-31")
        shifted = replay.aligned_peak(rows)
        self.assertIsNone(shifted["aggregate_observed_peak_when_aligned"])
        self.assertEqual(shifted["aggregate_peak_outer_bounds"], [814999880, 1011878369])

    def test_invalid_peak_date_and_unmatched_detail_fail(self):
        data = json.loads(RAW)
        for bad_date in ("2021-11-30", "2020-11-29"):
            x = deepcopy(data)
            x["state_details"]["DELAWARE"]["date_of_peak"] = bad_date
            with self.assertRaisesRegex(ValueError, "2020 month-end"):
                replay.build(json.dumps(x).encode())
        data["state_details"]["DELAWARE"]["peak_month_end"] = 1
        with self.assertRaisesRegex(ValueError, "unreconciled"):
            replay.build(json.dumps(data).encode())

    def test_interleaving_changes_peak_not_gross(self):
        paths = replay.build(RAW)["synthetic_constant_flow_different_peak"]
        for r in paths.values():
            self.assertEqual((r["opening"], r["end"], r["gross_advances"], r["gross_repayments"]),
                             (0, 0, 10, 10))
        self.assertEqual([paths[k]["peak"] for k in ("draws_first", "alternating")], [10, 5])
        with self.assertRaisesRegex(ValueError, "exceeds debt"):
            replay.advance_path((5, -6, 1))

    def test_table_parser_rejects_bad_frame(self):
        heading = "TABLE 3 SUMMARY OF OUTSTANDING ADVANCE STATUS\nBalance as of 1/1/2021\nsince 1/1/2020\n12/31/2019\n"
        with self.assertRaisesRegex(ValueError, "53 jurisdictions"):
            freeze.table_rows(heading + "OHIO 1 2 3")
        with self.assertRaisesRegex(ValueError, "duplicate jurisdiction"):
            freeze.table_rows(heading + "OHIO 1 2 3\nOHIO 3 2 1")

    def test_report_byte_replay(self):
        self.assertEqual(freeze.render(replay.build(RAW)),
                         Path(replay.__file__).with_name("report.json").read_text())
