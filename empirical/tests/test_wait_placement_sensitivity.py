from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from validation.wait_placement_sensitivity import assay


class WaitPlacementSensitivityTests(unittest.TestCase):
    def test_exact_thresholds_and_equality(self):
        rows = assay.report()["scenarios"]
        self.assertEqual([r["eventual_probability_must_exceed_for_possibility"] for r in rows],
                         [F(24800, 23079), F(41850, 42329), F(62000, 65079), F(62000, 69297)])
        for row in rows:
            t = row["eventual_probability_must_exceed_for_possibility"]
            lo, hi = row["conditional_timely_infimum_open"], row["conditional_timely_maximum_attained"]
            if t <= 1:
                self.assertFalse(assay.classify(t, lo, hi, F(31, 35))["strict_deterrence_possible"])
                self.assertTrue(assay.classify((t + 1) / 2, lo, hi, F(31, 35))["strict_deterrence_possible"])
            self.assertFalse(row["any_feasible_eventual_probability_guarantees_deterrence"])

    def test_open_infimum_and_zero_scale(self):
        at_lower = assay.classify(F(1, 2), F(2, 5), F(4, 5), F(1, 5))
        self.assertTrue(at_lower["strict_deterrence_guaranteed"])
        self.assertFalse(at_lower["timely_probability_infimum_attained"])
        at_upper = assay.classify(F(1, 2), F(2, 5), F(4, 5), F(2, 5))
        self.assertFalse(at_upper["strict_deterrence_possible"])
        zero = assay.classify(0, F(2, 5), F(4, 5), F(1, 5))
        self.assertTrue(zero["timely_probability_infimum_attained"])
        self.assertEqual(zero["timely_probability_attained_maximum"], 0)
        self.assertFalse(zero["strict_deterrence_possible"])

    def test_opposite_witnesses_preserve_moments_and_probability(self):
        report = assay.report()
        for row in report["scenarios"]:
            for case in row["probe_probabilities"]:
                if not case["strict_deterrence_possible"] or case["strict_deterrence_guaranteed"]:
                    continue
                p = case["eventual_placement_probability"]
                for name, law in row["paired_conditional_laws_for_all_mixed_probes"].items():
                    pts = law["years_and_mass"]
                    self.assertEqual(sum(m for _, m in pts), 1)
                    self.assertTrue(all(0 <= x <= row["assumed_max_wait_years"] and m >= 0
                                        for x, m in pts))
                    self.assertEqual(sum(x*m for x, m in pts), F(239, 100))
                    self.assertEqual(sum(x*x*m for x, m in pts), F(7873, 1000))
                    timely = p * sum(m for x, m in pts if x <= 3)
                    self.assertEqual(timely > F(31, 35), name == "strict_deterrence")

    def test_report_and_reject_invalid_bounds(self):
        path = Path(assay.__file__).with_name("report.json")
        self.assertEqual(json.loads(path.read_text()), json.loads(json.dumps(assay.report(), default=str)))
        for inputs in ((2, 0, 1, 1), (1, 1, 1, 1), (1, 0, 1, 0), (1, -1, 1, 1)):
            with self.subTest(inputs=inputs), self.assertRaises(ValueError):
                assay.classify(*inputs)
