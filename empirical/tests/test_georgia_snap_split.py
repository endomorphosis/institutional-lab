"""Recheck the public calendar and enumerate cumulative daily schedules."""
from datetime import date, timedelta
from fractions import Fraction
import json
from pathlib import Path
import tempfile
import unittest

from empirical.georgia_snap_split import replay as r


class GeorgiaSnapSplitTest(unittest.TestCase):
    def test_report_replay_and_exact_calendar(self):
        out = r.report()
        self.assertEqual(r.pretty(out), (r.HERE / "report.json").read_text())
        self.assertEqual(out["first_scheduled_date"], "2019-03-02")
        self.assertEqual(out["first_scheduled_fraction"], "1/2")
        self.assertEqual(out["total_scheduled_fraction"], "1")
        rows = out["suffix_bands_not_household_counts"]
        self.assertEqual(set(rows), {f"{lo:02d}-{lo+9:02d}" for lo in range(0, 100, 10)})
        for lo in range(0, 100, 10):
            table = rows[f"{lo:02d}-{lo+9:02d}"]
            first = date(2019, 3, 2)
            full = date(2019, 3, 5 + 2 * (lo // 10))
            half = Fraction(1, 2)
            dates = [first + timedelta(days=i) for i in range(-1, 24)]
            # Independent event-list crediting, with inclusive availability on the credited date.
            expected = [sum((credit for d, credit in [(first, half), (full, half)] if d <= now),
                            Fraction(0)) for now in dates]
            actual = [r.scheduled_fraction(now, first, full, half) for now in dates]
            self.assertEqual(actual, expected)
            self.assertEqual(next(d for d, v in zip(dates, actual) if v >= half), first)
            self.assertEqual(next(d for d, v in zip(dates, actual) if v >= Fraction(3, 4)), full)
            self.assertEqual(next(d for d, v in zip(dates, actual) if v == 1), full)
            self.assertEqual(table["regular_and_full_scheduled_date"], full.isoformat())
            self.assertEqual(table["elapsed_days_first_to_full"], (full-first).days)
            self.assertEqual(table["full_advance_days_vs_unsplit_regular_date"], 0)
            self.assertEqual(Fraction(table["scheduled_fraction_days_gained_vs_unsplit_regular_date"]),
                             sum(v - int(now >= full) for v, now in zip(expected, dates)))

    def test_preserve_both_published_and_elapsed_example_days(self):
        self.assertEqual(r.report()["prior_issuance_examples_not_linked_to_suffix_bands"], {
            "2019-01-14": {
                "agency_labeled_days_to_first_march_tranche": 46,
                "elapsed_calendar_days_to_first_march_tranche": 47,
                "strictly_intervening_calendar_dates": 46,
            },
            "2019-01-23": {
                "agency_labeled_days_to_first_march_tranche": 37,
                "elapsed_calendar_days_to_first_march_tranche": 38,
                "strictly_intervening_calendar_dates": 37,
            },
        })

    def test_bad_dates_fraction_and_raw_bytes(self):
        early, full = date(2019, 3, 2), date(2019, 3, 5)
        for e, f, h in [(full, early, Fraction(1, 2)), (early, full, Fraction(0)), (early, full, Fraction(1))]:
            with self.assertRaises(ValueError):
                r.scheduled_fraction(early, e, f, h)
        spec = json.loads((r.HERE / "source.json").read_text())
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            (folder / spec["georgia"]["file"]).write_text("<html></html>")
            with self.assertRaisesRegex(ValueError, "not the pinned"):
                r.report(folder)

    def test_verify_exact_sources_when_available(self):
        folder = r.HERE.parents[2] / "source"
        spec = json.loads((r.HERE / "source.json").read_text())
        present = [(folder / source["file"]).is_file() for source in spec.values()]
        if not any(present):
            self.skipTest("provide both pinned Georgia and GAO artifacts in ../source")
        self.assertTrue(all(present), "partially supplied Georgia/GAO source set")
        self.assertEqual(r.report(folder), r.report())
