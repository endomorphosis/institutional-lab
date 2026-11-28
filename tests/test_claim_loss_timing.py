from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest

from validation.claim_loss_timing.assay import bounds, report


class ClaimLossTimingTest(unittest.TestCase):
    def test_exact_report_replay(self):
        saved = (Path(__file__).resolve().parents[1]
                 / "validation/claim_loss_timing/report.json")
        self.assertEqual(json.dumps(report(), sort_keys=True, indent=2, default=str) + "\n",
                         saved.read_text())

    def test_opposite_signs_and_independence(self):
        out = report()["matched_marginal_experiment"]
        self.assertTrue(out["opposite_strict_preferences_feasible"])
        self.assertEqual(out["request_advantage_bounds"], [
            F(-1398569, 40000000), F(2462940391, 400000000000),
        ])
        independence = out["scenarios"]["independent"]["request_advantage"]
        self.assertEqual(independence, F(-6596868827, 1600000000000))

    def test_constructed_endpoint_and_independence_tables_preserve_marginals(self):
        for p, q in product((F(0), F(1, 4), F(2, 3), F(1)), repeat=2):
            out = bounds(1, F(9, 10), 7, 4, 1, p, q)
            for table in out["scenarios"].values():
                a, b, c, d = (table[k] for k in (
                    "loss_early", "loss_late", "no_loss_early", "no_loss_late",
                ))
                self.assertGreaterEqual(min(a, b, c, d), 0)
                self.assertEqual(a + b + c + d, 1)
                self.assertEqual(a + b, p)
                self.assertEqual(a + c, q)

    def test_exact_bounds_against_independent_joint_table_enumeration(self):
        for n in range(1, 9):
            discounts = (F(1, 2), F(7, 10), F(1))
            possible = ({}, {}, {})
            for a, b, c in product(range(n + 1), repeat=3):
                if a + b + c > n:
                    continue
                key = (a + b, a + c)
                for d, mapping in zip(discounts, possible):
                    amounts = [F(5, 2) * d**2] * a + [F(5, 2) * d**5] * b
                    value = F(1, 3) - sum(amounts) / n if amounts else F(1, 3)
                    mapping.setdefault(key, []).append(value)
            for d, mapping in zip(discounts, possible):
                for (p, q), vals in mapping.items():
                    got = bounds(F(1, 3), d, 2, 3, F(5, 2), F(p, n), F(q, n))
                    self.assertEqual(got["request_advantage_bounds"], [min(vals), max(vals)])

    def test_indifference_and_zero_timing_slope(self):
        for d, t, delay, f in ((F(1), 7, 4, 1), (F(9, 10), 7, 0, 1),
                               (F(0), 7, 4, 1), (F(9, 10), 7, 4, 0)):
            out = bounds(1, d, t, delay, f, F(1, 4), F(1, 4))
            self.assertFalse(out["opposite_strict_preferences_feasible"])
            self.assertIsNone(out["joint_early_loss_at_tie_when_slope_positive"])
            self.assertEqual(*out["request_advantage_bounds"])
        touch = bounds(F(1, 4), F(1, 2), 0, 4, 1, F(1, 4), F(1, 4))
        self.assertEqual(touch["request_advantage_bounds"][0], 0)
        self.assertFalse(touch["opposite_strict_preferences_feasible"])

    def test_input_validation(self):
        for args in ((1.0, 1, 7, 4, 1, 0, 0),
                     (1, F(3, 2), 7, 4, 1, 0, 0),
                     (1, 1, -1, 4, 1, 0, 0),
                     (1, 1, 7, True, 1, 0, 0),
                     (1, 1, 7, 4, -1, 0, 0),
                     (1, 1, 7, 4, 1, F(-1, 4), 0),
                     (1, 1, 7, 4, 1, 0, 2)):
            with self.assertRaises(ValueError):
                bounds(*args)
