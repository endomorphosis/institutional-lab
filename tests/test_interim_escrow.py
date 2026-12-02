from dataclasses import replace
from fractions import Fraction as Q
import json
from pathlib import Path
import unittest

from institutional_lab.interim_escrow import Fixture, Screening, arm, comparison, report


BASE = Fixture(20, 20, 20, 9, Q(1), Screening(Q(1, 2), Q(0)),
               Screening(Q(3, 5), Q(1, 2)))


class TestInterimEscrow(unittest.TestCase):
    def test_both_strict_reversals_and_ties(self):
        self.assertEqual(comparison(BASE), (-1, Q(12, 5)))
        precise = replace(BASE, gain=11, restraint=Screening(Q(1, 10), Q(0)))
        self.assertEqual(comparison(precise), (1, Q(-12, 5)))
        self.assertEqual(comparison(replace(BASE, fee_per_unit=Q(5, 17))), (-1, 0))

    def test_cash_buffer_and_zero_penalty(self):
        self.assertEqual(comparison(replace(BASE, liquidity=40)), (-1, -1))
        self.assertEqual(comparison(replace(BASE, fee_per_unit=0)), (-1, -1))
        self.assertEqual(comparison(replace(BASE, penalty=0)), (9, 9))
        self.assertEqual(arm(BASE, extract=True).flagged_shortfall, 11)

    def test_invalid_inputs(self):
        for args in ((Q(1, 4), Q(1, 3)), (Q(-1), Q(0)), (Q(2), Q(0))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                Screening(*args)
        with self.assertRaises(TypeError):
            Screening(0.5, Q(0))
        with self.assertRaises(ValueError):
            replace(BASE, liquidity=19)
        with self.assertRaises(ValueError):
            replace(BASE, fee_per_unit=Q(-1))

    def test_report_snapshot(self):
        path = Path(__file__).resolve().parents[1] / "validation/interim_escrow/report.json"
        self.assertEqual(report(), json.loads(path.read_text()))
