from collections import Counter
from datetime import date
from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.archigos_calendar_observation.assay import Spell, state_series
from empirical.archigos_snapshot_calibration import assay


class SnapshotCalibrationTests(unittest.TestCase):
    def test_sparse_features_and_truth_reuse_strict_coverage(self):
        def d(m, day):
            return date(1980, m, day)
        states = state_series([
            Spell("a", 1, "a", d(1, 1), d(1, 10), "Regular"),
            Spell("b", 1, "b", d(1, 10), d(1, 12), "Irregular"),
            Spell("c", 1, "c", d(1, 12), d(9, 1), "Regular"),
            Spell("d", 1, "d", d(9, 2), d(12, 1), "Still in Office"),
        ])
        result = assay.cells(states, (d(1, 1), d(10, 1)), after=True)
        self.assertEqual(dict(result), {(1, 1980, True): {1: 1}, (1, 1980, False): {0: 1}})

    def test_training_matches_average_and_has_no_unseen_class_fallback(self):
        hist = (Counter({0: 3, 1: 1}), Counter({0: 1, 1: 1}))
        fit = assay.fit(hist)
        self.assertEqual(fit["pooled_add_on"], (F(1, 3), F(1, 3)))
        self.assertEqual(fit["endpoint_add_on"], (F(1, 4), F(1, 2)))
        for label in ("pooled_add_on", "endpoint_add_on"):
            self.assertEqual(assay.score(hist, fit[label])["signed_count_error"], 0)
        with self.assertRaisesRegex(ValueError, "both endpoint classes"):
            assay.fit((hist[0], Counter()))

    def test_improved_interval_loss_can_worsen_state_totals(self):
        fit = assay.fit((Counter({0: 3, 1: 1}), Counter({0: 1, 1: 1})))
        held = {(101, 1980, True): Counter({1: 1}), (102, 1980, False): Counter({0: 3})}
        scores = assay.evaluate(held, fit)
        raw, correction = scores["raw_count"], scores["endpoint_add_on"]
        self.assertEqual(raw["interval_mse"], F(1, 4))
        self.assertEqual(correction["interval_mse"], F(7, 64))
        self.assertEqual(raw["sum_absolute_state_count_error"], 1)
        self.assertEqual(correction["sum_absolute_state_count_error"], F(5, 4))

    def test_pinned_holdout_matches_calendar_replay(self):
        report = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        previous_report = Path(assay.__file__).parents[1]/"archigos_calendar_observation"/"report.json"
        quarters = json.loads(previous_report.read_text())["calendars"]["quarter_start"]["panels"]
        for side, panel in report["panels"].items():
            h = panel["holdout"]
            raw, corrected = h["raw_count"], h["endpoint_add_on"]
            self.assertEqual(raw["raw_count"], quarters[side]["endpoint_changes"])
            self.assertEqual(raw["archive_ends"], quarters[side]["covered_archive_ends"])
            self.assertEqual(raw["windows"], quarters[side]["covered_intervals"])
            self.assertLess(F(corrected["interval_mse"]), F(raw["interval_mse"]))
            self.assertGreater(F(corrected["sum_absolute_state_count_error"]),
                               F(raw["sum_absolute_state_count_error"]))
            self.assertEqual(sum(p["raw_count"]["windows"]
                                 for p in panel["holdout_by_decade"].values()), raw["windows"])
