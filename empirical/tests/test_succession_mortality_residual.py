from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from validation.succession_life_table.residual import BaselineExceedsTarget, allocate, evaluate


class SuccessionMortalityResidualTests(unittest.TestCase):
    def test_exact_conditional_risk_vs_naive_stacking(self):
        budget = allocate(F(1, 5), F(1, 10))
        self.assertEqual(budget.additional_unconditional, F(1, 10))
        self.assertEqual(budget.additional_conditional, F(1, 9))
        self.assertEqual((1 - budget.baseline) * (1 - budget.additional_conditional), F(4, 5))
        self.assertNotEqual((1 - F(1, 10)) * (1 - F(1, 5)), F(4, 5))

    def test_boundaries_and_overshoot(self):
        self.assertEqual(allocate(F(0), F(0)).additional_conditional, F(0))
        self.assertEqual(allocate(F(1), F(0)).additional_conditional, F(1))
        self.assertEqual(allocate(F(3, 5), F(3, 5)).additional_conditional, F(0))
        self.assertIsNone(allocate(F(1), F(1)).additional_conditional)
        with self.assertRaises(BaselineExceedsTarget):
            allocate(F(99, 100), F(1))
        with self.assertRaises(ValueError):
            allocate(F(3, 2), F(0))
        with self.assertRaises(TypeError):
            allocate(.2, F(1, 10))

    def test_residual_against_direct_finite_headcount_enumeration(self):
        for entrants in range(1, 12):
            for base in range(entrants + 1):
                for total in range(entrants + 1):
                    options = [n for n in range(entrants - base + 1) if base + n == total]
                    if not options:
                        with self.assertRaises(BaselineExceedsTarget):
                            allocate(F(total, entrants), F(base, entrants))
                    else:
                        row = allocate(F(total, entrants), F(base, entrants))
                        self.assertEqual(row.additional_unconditional * entrants, options[0])

    def test_reproduced_historical_targets_and_synthetic_counterexample(self):
        path = Path(__file__).resolve().parents[2] / "validation/succession_life_table/residual_report.json"
        data = evaluate()
        self.assertEqual(data, json.loads(path.read_text()))
        self.assertEqual(data["results"]["1/20"]["feasible_stratum_periods"], 4)
        self.assertEqual(data["results"]["1/10"]["infeasible_intervals"], 3)
