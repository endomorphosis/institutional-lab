from datetime import date
import json
from pathlib import Path
import unittest

from empirical.archigos_calendar_observation import assay


def day(n):
    return date(2011, 1, n)


def spell(i, start, end, code, person=None):
    return assay.Spell(str(i), 616, str(i) if person is None else person,
                       day(start), day(end), code)


class CalendarObservationTests(unittest.TestCase):
    def test_tunisia_boundary_convention_does_not_choose_a_compressed_cause(self):
        rows = [spell(1, 1, 14, "Irregular"), spell(2, 14, 15, "Regular"),
                spell(3, 15, 31, "Still in Office")]
        stats, causes = assay.replay(rows, [day(2), day(30)], after=True)
        self.assertEqual(stats["endpoint_changes"], 1)
        self.assertEqual(stats["short_spells_seen"], 0)
        for code in ("Regular", "Irregular"):
            self.assertEqual(causes[code], {"compressed_change": 1})
        for after, snapshot in ((True, day(14)), (False, day(15))):
            stats, causes = assay.replay(rows, [day(2), snapshot, day(30)], after=after)
            self.assertEqual(stats["endpoint_changes"], 2)
            self.assertEqual(stats["short_spells_seen"], 1)
            for code in ("Regular", "Irregular"):
                self.assertEqual(causes[code], {"singleton_change": 1})

    def test_gap_with_both_endpoints_present_is_not_imputed_or_bridged(self):
        rows = [spell(1, 1, 8, "Regular"), spell(2, 10, 30, "Still in Office")]
        stats, causes = assay.replay(rows, [day(4), day(25), day(31)], after=True)
        self.assertEqual(stats["interior_gap_intervals"], 1)
        self.assertEqual(stats["unobserved_endpoint_intervals"], 1)
        self.assertEqual(stats["endpoint_changes"], 0)
        self.assertEqual(causes["Regular"], {"interior_gap": 1})

    def test_same_person_return_and_same_day_spell(self):
        rows = [spell(1, 1, 8, "Regular", "A"), spell(2, 8, 8, "Irregular"),
                spell(3, 8, 12, "Regular", "B"), spell(4, 12, 30, "Still in Office", "A")]
        for after in (True, False):
            stats, causes = assay.replay(rows, [day(2), day(29)], after=after,
                                         refinement=[day(2), day(9), day(29)])
            self.assertEqual(stats["endpoint_changes"], 0)
            self.assertEqual(stats["return_with_intervening_person"], 1)
            self.assertEqual(stats["covered_zero_day_ends"], 1)
            self.assertEqual(stats["same_coverage_monthly_changes"], 2)
            self.assertEqual(causes["Regular"], {"stable_endpoints": 2})
            self.assertEqual(causes["Irregular"], {"stable_endpoints": 1})

    def test_rejects_overlap_and_duplicate_rows(self):
        first = spell(1, 1, 8, "Regular")
        with self.assertRaisesRegex(ValueError, "overlap"):
            assay.state_series([first, spell(2, 7, 12, "Regular")])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            assay.state_series([first, first])

    def test_frozen_report_conserves_ends_and_pairs_refinement(self):
        report = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual(report["source_spells"], 3409)
        self.assertEqual(report["source_state_codes"], 188)
        by_side = {}
        for name, schedule in report["calendars"].items():
            for side, panel in schedule["panels"].items():
                n = sum(panel["end_totals"].values())
                by_side.setdefault(side, n)
                self.assertEqual(by_side[side], n)
                self.assertEqual(report["source_state_codes"] * (schedule["snapshot_dates"]-1),
                                 sum(panel[k] for k in ("covered_intervals",
                                     "unobserved_endpoint_intervals", "interior_gap_intervals")))
                self.assertEqual(panel["covered_archive_ends"]-panel["endpoint_changes"],
                                 panel["covered_count_shortfall"])
                if name == "quarter_start":
                    self.assertLess(panel["endpoint_changes"], panel["same_coverage_monthly_changes"])
                    self.assertLess(panel["same_coverage_monthly_changes"], panel["covered_archive_ends"])
        self.assertEqual(by_side, {"after": 933, "before": 933})
