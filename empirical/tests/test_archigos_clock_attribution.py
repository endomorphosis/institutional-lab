from fractions import Fraction as F
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import unittest

from empirical.archigos_annual_clock.attribution import contrasts, crossed_paths, evaluate
from empirical.archigos_joint_trajectories.assay import FULL, VALID, margins


class ArchigosClockAttributionTest(unittest.TestCase):
    def test_cross_uses_fixed_first_year_and_requested_late_components(self):
        a = dict.fromkeys(FULL, F(0))
        a["regular_exit", "regular_exit"] = F(1, 2)
        a["continuing", "irregular_exit"] = F(1, 8)
        a["continuing", "regular_exit"] = F(1, 8)
        a["continuing", "continuing"] = F(1, 4)
        b = dict(a)
        b["continuing", "continuing"] = F(1, 8)
        b["continuing", "regular_exit"] = F(0)
        b["continuing", "irregular_exit"] = F(3, 8)
        models = crossed_paths(a, b)
        fc, cf = (models[k] for k in ("fitted_duration_constant_mix", "constant_duration_fitted_mix"))
        self.assertEqual(fc["continuing", "irregular_exit"], F(3, 16))
        self.assertEqual(cf["continuing", "irregular_exit"], F(1, 4))
        for law in models.values():
            self.assertEqual(sum(law.values()), 1)
            self.assertEqual(margins(law)[0], margins(a)[0])
        for path in VALID:
            v = contrasts(models, path)
            self.assertEqual(v["duration_average"] + v["mix_average"], v["total"])
            self.assertEqual(v["duration_average"] - v["mix_average"], v["duration_minus_mix"])

    def test_no_late_mass_does_not_invent_a_cause_mix(self):
        law = dict.fromkeys(FULL, F(0))
        law["continuing", "continuing"] = F(1)
        with self.assertRaisesRegex(ValueError, "undefined"):
            crossed_paths(law, law)

    def test_retained_report_and_matched_evaluation(self):
        actual = evaluate()
        path = Path(__file__).resolve().parents[1] / "archigos_annual_clock/attribution_report.json"
        self.assertEqual(path.read_text(),
                         json.dumps(actual, sort_keys=True, indent=2, default=str) + "\n")
        for window, n in (("training", 652), ("held_out", 944), ("right_edge", 196)):
            comparison = actual["comparisons"][window]["all_entries"]
            self.assertTrue(all(v["n"] == n for v in comparison.values()))
        right = actual["comparisons"]["right_edge"]["all_entries"]
        self.assertTrue(all(v["unresolved"] == 97 for v in right.values()))

    def test_refuses_changed_inputs(self):
        with TemporaryDirectory() as work:
            path = Path(work) / "changed"
            path.write_text("{}")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                evaluate(forecasts=path)
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                evaluate(observations=path)
