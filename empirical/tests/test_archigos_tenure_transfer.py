from collections import Counter
from datetime import date
from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.archigos_annual_clock.tenure_transfer import (
    compatible_paid_counts, evaluate, summarize,
)

RAW = Path("../source/Archigos_4.1_stata14.dta")
REPORT = Path(__file__).resolve().parents[1] / "archigos_annual_clock/tenure_transfer_report.json"


class ArchigosTenureTransferTest(unittest.TestCase):
    def test_calendar_event_and_censor_at_same_anniversary(self):
        start = date(2012, 2, 29)
        end = date(2013, 2, 28)
        self.assertEqual(compatible_paid_counts(start, end, "Regular"), (0,))
        self.assertEqual(compatible_paid_counts(start, end, "Unknown"), (0,))
        self.assertEqual(compatible_paid_counts(start, end, "Still in Office"), (1, 2, 3, 4, 5))
        self.assertEqual(compatible_paid_counts(start, date(2017, 2, 28), "Still in Office"), (5,))

    def test_aggregate_sharp_bounds_and_strict_disjointness(self):
        prior = {"scenarios": [{"discount": "1", "constant_annual_pv": "2",
                                "two_horizon_pv": {"lower": "3", "upper": "4"},
                                "bounded_gain_example": "strict_restraint_for_all_paths"}]}
        row = summarize(Counter({(0,): 2, (1, 2, 3, 4, 5): 1}), prior, F(2))
        s, = row["scenarios"]
        self.assertEqual(s["archival_pv"], [F(1, 3), F(5, 3)])
        self.assertEqual(s["comparison"], "archive_range_below_frozen_band")
        self.assertEqual(s["archive_gain_class"], "strict_extraction_for_all_paths")

    def test_retained_transfer_failure_not_pooled_away(self):
        report = json.loads(REPORT.read_bytes())
        held = report["windows"]["held_out"]
        tail = report["windows"]["right_edge"]
        self.assertEqual((held["Regular"]["n"], held["Irregular"]["n"]), (838, 106))
        self.assertEqual((tail["Irregular"]["n"], tail["Irregular"]["unresolved"]), (11, 2))
        for s in tail["Irregular"]["scenarios"]:
            self.assertEqual(s["comparison"], "archive_range_below_frozen_band")
            self.assertLess(F(s["archival_pv"][1]), F(report["gain"]))
        for g in held.values():
            self.assertTrue(all(s["comparison"] == "all_archive_completions_in_frozen_band"
                                for s in g["scenarios"]))

    @unittest.skipUnless(RAW.is_file(), "provide exact Archigos Stata source in ../source")
    def test_regenerate_from_source(self):
        self.assertEqual(REPORT.read_text(),
                         json.dumps(evaluate(RAW), sort_keys=True, indent=2, default=str) + "\n")
