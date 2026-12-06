from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from empirical.archigos_annual_clock.audit import constant_path, evaluate
from empirical.archigos_joint_trajectories.assay import CLASSES, VALID, margins


class ArchigosAnnualClockTest(unittest.TestCase):
    def test_exact_constant_hazard_and_absorption(self):
        first = dict.fromkeys(CLASSES, F(0))
        first.update(continuing=F(1, 2), regular_exit=F(1, 3), other_exit=F(1, 6))
        result = constant_path(first)
        self.assertEqual(margins(result)[0], first)
        self.assertEqual(sum(result.values()), 1)
        self.assertEqual(result["continuing", "continuing"], F(1, 32))
        self.assertEqual(result["continuing", "regular_exit"], F(5, 16))
        self.assertEqual(result["continuing", "other_exit"], F(5, 32))
        self.assertFalse(any(p for k, p in result.items() if k not in VALID))

    def test_boundaries_and_invalid_probability_mass(self):
        for name in ("continuing", "regular_exit"):
            first = dict.fromkeys(CLASSES, F(0))
            first[name] = F(1)
            self.assertEqual(constant_path(first)[name, name], 1)
        with self.assertRaisesRegex(ValueError, "sum to one"):
            constant_path(dict.fromkeys(CLASSES, F(0)))

    def test_replays_matched_historical_windows(self):
        result = evaluate()
        for models in result["laws"].values():
            a, b = models["constant_annual"], models["two_horizon"]
            self.assertEqual(a["one_year"], b["one_year"])
            self.assertNotEqual(a["five_year"], b["five_year"])
        groups = result["constant_minus_two_horizon_joint_brier"]
        self.assertEqual({k: v["n"] for k, v in groups.items()},
                         dict(training=652, held_out=944, right_edge=196))
        self.assertEqual(groups["right_edge"]["unresolved"], 97)
        self.assertGreater(groups["held_out"]["paired_gap"][0], 0)
        lo, hi = groups["right_edge"]["paired_gap"]
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)
        for v in groups.values():
            self.assertEqual(sum(group["n"] for group in v["by_entry"].values()), v["n"])
            for i in range(2):
                self.assertEqual(sum(group["n"] * group["paired_gap"][i]
                                     for group in v["by_entry"].values()),
                                 v["n"] * v["paired_gap"][i])

    def test_retained_report_matches_replay(self):
        path = Path(__file__).resolve().parents[1] / "archigos_annual_clock/report.json"
        self.assertEqual(path.read_text(),
                         json.dumps(evaluate(), sort_keys=True, indent=2, default=str) + "\n")

    def test_archive_drift_is_refused(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "changed"
            path.write_text("{}")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                evaluate(path)
