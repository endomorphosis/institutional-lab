from fractions import Fraction
import json
from pathlib import Path
import unittest

from validation.succession_life_table.monotone import evaluate, evaluate_stratum


class SuccessionMortalityMonotoneTests(unittest.TestCase):
    def test_monotone_compatibility_and_strict_two_year_case(self):
        grid = range(50, 91, 5)
        table = dict(zip(grid, (65536, 65536, 49152, 24576, 12288, 6144, 3072, 1536, 768)))
        self.assertFalse(evaluate_stratum(table)["two_year_equality_feasible"])
        table[70] = 15000
        with self.assertRaisesRegex(ValueError, "anchors violate"):
            evaluate_stratum(table)

    def test_flat_shape_boundary(self):
        table = dict.fromkeys(range(50, 91, 5), 1)
        fit = evaluate_stratum(table)
        self.assertTrue(fit["two_year_equality_feasible"])
        self.assertEqual(Fraction(fit["seven_year_conservative_lower_bound"]), 0)

    def test_historical_stratum_receipts(self):
        path = Path(__file__).resolve().parents[2] / "validation/succession_life_table/monotone_report.json"
        report = evaluate()
        self.assertEqual(report, json.loads(path.read_text()))
        for strata in report["results"].values():
            for row in strata.values():
                self.assertTrue(row["two_year_equality_feasible"])
                self.assertGreater(Fraction(row["seven_year_conservative_lower_bound"]), Fraction(39, 1000))
