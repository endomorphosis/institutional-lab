import copy
from datetime import date
from fractions import Fraction
import json
import os
from pathlib import Path
import tempfile
import unittest

from empirical.rail_transfer.replay import HERE, counts_by_side, extract, pinned, render


class RailTransferTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((HERE / "report.json").read_text())
        cls.pin = json.loads((HERE / "sources.json").read_text())
        cls.source = cls.report["source"]

    def test_exact_frozen_replay(self):
        got = json.dumps(render(self.source, self.pin), indent=2, sort_keys=True) + "\n"
        self.assertEqual(got, (HERE / "report.json").read_text())

    def test_all_boundary_dates_and_same_neighboring_rosters(self):
        self.assertEqual(len(self.source["sub_operator_rows"]), 44)
        events = self.report["events"]
        self.assertEqual({k: tuple(v["calendar_quarter_days_pre_post"]) for k,v in events.items()},
                         {"South Western Railway": (54,37), "c2c": (19,73),
                          "Greater Anglia": (11,81), "West Midlands Trains": (31,59)})
        for op, v in events.items():
            cut = self.source["transfers"][op]["date"]
            self.assertEqual(cut, self.source["periods"][v["window_periods"][2]][0])
            self.assertEqual(v["period_days"][1:3], [28, 28])
            self.assertEqual(v["synthetic_transfer_one_day_later_first_post_period_days_pre_post"], [1,27])

    def test_greater_anglia_changes_sign_under_loss_definition(self):
        v = self.report["events"]["Greater Anglia"]["last_before_vs_first_after"]
        self.assertEqual(v["interior_zero_weight"], "606508/1296455")
        a, b = map(Fraction, (v["full_rate_change"], v["partial_rate_change"]))
        w = Fraction(v["interior_zero_weight"])
        self.assertEqual(a + w*b, 0)
        self.assertGreater(a, 0)
        self.assertLess(a + b/2, 0)
        self.assertIsNone(self.report["events"]["Greater Anglia"]["two_period_pooled"]["interior_zero_weight"])

    def test_all_adjacent_and_pooled_half_weight_directions(self):
        expected = {"South Western Railway": 1, "c2c": 1, "Greater Anglia": -1, "West Midlands Trains": -1}
        for op, v in self.report["events"].items():
            for kind in ("last_before_vs_first_after", "two_period_pooled"):
                a = Fraction(v[kind]["weighted_rate_change"]["1/2"])
                self.assertGreater(a*expected[op], 0)

    def test_quarter_is_not_pure_or_daily_counted(self):
        v = self.report["events"]["South Western Railway"]["illustrative_quarter_train_exposure"]
        lo, hi = map(Fraction, v["post_share_without_daily_counts"])
        self.assertEqual((lo, hi), (Fraction(43035,127563), Fraction(87039,171567)))
        self.assertLess(lo, Fraction(v["post_share_days_prorated_planned"]))
        self.assertLess(Fraction(v["post_share_days_prorated_planned"]), hi)
        self.assertFalse(v["actual_quarter_train_share_observed"])

    def test_clipped_half_open_day_split(self):
        lo, hi = date(2025,5,25), date(2025,6,22)
        for t, want in ((date(2025,5,24),(0,28)), (lo,(0,28)), (date(2025,5,26),(1,27)), (hi,(28,0))):
            self.assertEqual(counts_by_side(lo, hi, t), want)
        with self.assertRaises(ValueError):
            counts_by_side(hi, lo, lo)

    def test_bad_rows_and_misaligned_cut_are_not_silently_supplied(self):
        for mutate in (
            lambda v: v["sub_operator_rows"].append(v["sub_operator_rows"][0]),
            lambda v: v["sub_operator_rows"].pop(),
            lambda v: v["sub_operator_rows"][0].update(trains_planned=1),
            lambda v: v["transfers"]["c2c"].update(date="2025-07-21"),
        ):
            s = copy.deepcopy(self.source)
            mutate(s)
            with self.assertRaises(ValueError):
                render(s, self.pin)

    def test_same_size_corrupt_source_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            base = Path(d)
            p = self.pin["files"]["periods.ods"]
            (base / "periods.ods").write_bytes(b"X" * p["bytes"])
            with self.assertRaisesRegex(ValueError, "source mismatch"):
                pinned(base, "periods.ods", p)

    @unittest.skipUnless(os.environ.get("ORR_TRANSFER_SOURCE_DIR"), "optional pinned public rail sources")
    def test_all_four_original_sources(self):
        self.assertEqual(extract(Path(os.environ["ORR_TRANSFER_SOURCE_DIR"]), self.pin), self.source)
