from fractions import Fraction
import json
from pathlib import Path
import unittest

from empirical.california_voucher_funnel import replay


class CaliforniaVoucherFunnelTests(unittest.TestCase):
    def test_source_counts_and_distinct_denominators(self):
        self.assertEqual((replay.ORANGE.evaluated, replay.ORANGE.approved, replay.ORANGE.housed),
                         (1491, 999, 721))
        self.assertEqual((replay.RIVERSIDE.evaluated, replay.RIVERSIDE.approved,
                          replay.RIVERSIDE.housed), (15487, 2125, 1532))
        for f in (replay.ORANGE, replay.RIVERSIDE):
            self.assertEqual(f.approval * f.placement_given_approval, f.placement)
            self.assertEqual(round(float(f.placement_given_approval) * 100), 72)
        self.assertGreater(replay.ORANGE.placement - replay.RIVERSIDE.placement,
                           Fraction(38, 100))

    def test_exact_decomposition_both_orders_and_symmetric(self):
        hi, lo = replay.ORANGE, replay.RIVERSIDE
        parts = replay.decompose(hi, lo)
        gap = hi.placement - lo.placement
        for row in parts.values():
            a, q = map(Fraction, row.values())
            self.assertEqual(a + q, gap)
            self.assertGreater(a, gap * Fraction(99, 100))
        for key in parts["symmetric"]:
            self.assertEqual(Fraction(parts["symmetric"][key]),
                             (Fraction(parts["approval_first"][key]) +
                              Fraction(parts["placement_first"][key])) / 2)
        reverse = replay.decompose(lo, hi)
        for key in parts["symmetric"]:
            self.assertEqual(Fraction(parts["symmetric"][key]),
                             -Fraction(reverse["symmetric"][key]))

    def test_fixed_approval_ceiling_and_common_72pct(self):
        self.assertLess(replay.RIVERSIDE.approval, replay.ORANGE.placement)
        self.assertGreater(replay.ORANGE.placement - replay.RIVERSIDE.approval,
                           Fraction(34, 100))
        for f in (replay.ORANGE, replay.RIVERSIDE):
            self.assertLess(abs(f.placement - f.approval * replay.COMMON_PLACEMENT),
                            Fraction(2, 1000))

    def test_zero_approval_not_imputed_and_bad_counts_rejected(self):
        f = replay.Funnel(5, 0, 0)
        self.assertIsNone(f.placement_given_approval)
        self.assertEqual(f.placement, 0)
        with self.assertRaises(ValueError):
            replay.decompose(replay.ORANGE, f)
        for triple in ((0, 0, 0), (5, 1, 2), (5, 6, 0), (5, 1, -1)):
            with self.subTest(triple=triple), self.assertRaises(ValueError):
                replay.Funnel(*triple)

    def test_reproducible_report(self):
        path = Path(replay.__file__).with_name("report.json")
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), replay.report())
