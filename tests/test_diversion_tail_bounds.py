from fractions import Fraction
from itertools import product
import json
from pathlib import Path
import unittest
from unittest.mock import patch

from validation.diversion_tail_bounds import assay


class DiversionTailBoundsTests(unittest.TestCase):
    def test_report_replays_frozen_receipt_prefix(self):
        stored = json.loads(Path(assay.__file__).with_name("report.json").read_text())
        self.assertEqual(assay.report(), stored)
        cases = stored["cases"]
        self.assertEqual(len(cases), 4)
        self.assertEqual([c["observed_request_minus_no_request_cash"] for c in cases],
                         [[1, 0, 0, 0, 0, 0, 0]] * 3 + [[1, -1, -1, 1, 1, -1, 0]])
        self.assertTrue(all(c["first_omitted_exponent"] == 7 for c in cases))
        with patch.object(assay, "SOURCE_SHA256", "different"):
            with self.assertRaisesRegex(ValueError, "checksum"):
                assay.report()

    def test_exhaustive_signed_schedules_attain_both_bounds(self):
        # A length-four tail contains all witnesses when budget is at most four.
        for cap in (1, 2, 3):
            for discount in (Fraction(0), Fraction(1, 2), Fraction(9, 10), Fraction(1)):
                with self.subTest(cap=cap, discount=discount):
                    extrema = [[Fraction(0), Fraction(0)] for _ in range(5)]
                    weights = [discount**t for t in range(2, 6)]
                    for flows in product(range(-cap, cap + 1), repeat=4):
                        budget = sum(map(abs, flows))
                        if budget > 4:
                            continue
                        value = sum((w * x for w, x in zip(weights, flows)), Fraction(0))
                        for bounds in extrema[budget:]:
                            bounds[0] = min(bounds[0], value)
                            bounds[1] = max(bounds[1], value)
                    for budget, bounds in enumerate(extrema):
                        radius, witness = assay.finite_tail(2, discount, cap, budget)
                        self.assertEqual(bounds, [-radius, radius])
                        self.assertEqual(sum(witness), budget)
                        self.assertTrue(all(0 < unit <= cap for unit in witness))
                        self.assertEqual(sum(x * w for x, w in zip(witness, weights)), radius)

    def test_boundary_examples_and_cap_only_limit(self):
        self.assertEqual(assay.cap_only_tail(7, Fraction(1, 2), 1), Fraction(1, 64))
        self.assertEqual(assay.cap_only_tail(7, Fraction(0), 1), 0)
        self.assertEqual(assay.finite_tail(7, Fraction(1), 2, 7), (7, [2, 2, 2, 1]))
        tail, witness = assay.finite_tail(7, Fraction(9, 10), 1, 1)
        self.assertEqual(witness, [1])
        self.assertEqual(tail, Fraction(4782969, 10000000))
        self.assertLess(Fraction(8461, 100000) - tail, 0)
        self.assertGreater(1 - tail, 0)

    def test_strict_weak_and_zero_classifications(self):
        for a, b, want in ((1, 2, "strict_request_for_every_tail"),
                           (-2, -1, "strict_no_request_for_every_tail"),
                           (0, 0, "tie_for_every_tail"),
                           (0, 3, "no_tail_strictly_favors_no_request"),
                           (-1, 0, "no_tail_strictly_favors_request"),
                           (-1, 3, "both_strict_rankings_attainable")):
            self.assertEqual(assay.sign_scope(a, b), want)

    def test_rejects_invalid_caps_and_unbounded_undiscounted_stream(self):
        for invalid in ((0, Fraction(1), 1, 0), (1, 0.9, 1, 0), (1, Fraction(2), 1, 0),
                        (1, Fraction(1), 0, 0), (1, Fraction(1), 1, -1),
                        (1, Fraction(1), 1, True)):
            with self.assertRaises(ValueError):
                assay.finite_tail(*invalid)
        with self.assertRaisesRegex(ValueError, "finite undiscounted"):
            assay.cap_only_tail(7, Fraction(1), 1)
        with self.assertRaisesRegex(ValueError, "Reversed"):
            assay.sign_scope(1, -1)
