from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from empirical.archigos_annual_clock.tenure_exposure import (
    classify, evaluate, payout, two_horizon_bounds,
)


class ArchigosTenureExposureTest(unittest.TestCase):
    def test_enumeration_and_sharp_witnesses(self):
        for first, last, discount in product(range(5), range(5), (F(0), F(19, 20), F(1))):
            if last > first:
                continue
            s1, s5 = F(first, 4), F(last, 4)
            compatible = ([s1, F(a, 4), F(b, 4), F(c, 4), s5]
                          for a, b, c in product(range(last, first + 1), repeat=3) if a >= b >= c)
            scores = [sum(p * discount**i for i, p in enumerate(s, 1)) for s in compatible]
            bounds = two_horizon_bounds(s1, s5, discount)
            self.assertEqual((bounds["lower"], bounds["upper"]), (min(scores), max(scores)))
            for key in ("lower", "upper"):
                self.assertEqual(payout(bounds[key + "_witness"], discount), bounds[key])

    def test_reversal_and_preserved_negative_controls(self):
        report = evaluate()
        gain = report["example_immediate_gain"]
        irregular = report["rows"]["Irregular"]["scenarios"]
        regular = report["rows"]["Regular"]["scenarios"]
        for row in irregular[1:]:
            lo, hi = row["open_gain_interval_constant_extracts_all_compatible_paths_restrain"]
            self.assertLess(lo, gain)
            self.assertLess(gain, hi)
        self.assertEqual(irregular[0]["bounded_gain_example"], "both_strict_signs_feasible")
        self.assertIsNone(regular[1]["open_gain_interval_constant_extracts_all_compatible_paths_restrain"])
        self.assertEqual(regular[1]["bounded_gain_example"], regular[1]["constant_gain_example"])

    def test_invalid_inputs_and_endpoint_ties(self):
        for args in ((0, 1, 1), (1, 0, 2), (1., 0, 1)):
            with self.assertRaises(ValueError):
                two_horizon_bounds(*args)
        self.assertEqual(classify(1, 2, 1), "weak_restraint_with_tie")
        self.assertEqual(classify(1, 2, 2), "weak_extraction_with_tie")
        self.assertEqual(classify(2, 2, 2), "tie_for_all_paths")

    def test_frozen_report_and_pin(self):
        path = Path(__file__).resolve().parents[1] / "archigos_annual_clock/tenure_exposure_report.json"
        self.assertEqual(path.read_text(),
                         json.dumps(evaluate(), sort_keys=True, indent=2, default=str) + "\n")
        with TemporaryDirectory() as folder:
            altered = Path(folder) / "changed"
            altered.write_text("{}")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                evaluate(altered)
