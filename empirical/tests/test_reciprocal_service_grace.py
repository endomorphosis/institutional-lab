import json
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from validation.reciprocal_service_grace.assay import compare, report


def prefix(a, d, t, c, b):
    """Directly propagate role mass and discount payoffs for dates 1..t."""
    mass, future = F(1), F(0)
    for date in range(1, t+1):
        mass = a*mass+(1-a)*(1-mass)
        future += d**date * (b*(1-mass)-c*mass)
    return future


class ReciprocalServiceGraceTests(unittest.TestCase):
    def test_independent_prefix_and_tail(self):
        c, b = 3800, 19000
        for a, d in product((F(0), F(1, 10), F(1, 2), F(9, 10), F(1)),
                            (F(0), F(1, 2), F(11, 20), F(4, 5))):
            # One branch honors, beginning with today's donation; the
            # other never pays today and receives only the notice prefix.
            honor_approx = -c+prefix(a, d, 150, c, b)
            tail = d**151 * max(c, b)/(1-d)
            for t in range(9):
                with self.subTest(a=a, d=d, t=t):
                    row = compare(a, d, t)
                    self.assertEqual(row["refusal_value"], prefix(a, d, t, c, b))
                    self.assertLessEqual(abs(row["honor_value"]-honor_approx), tail)
                    self.assertLessEqual(abs(row["gain_from_honoring"]-
                                             (honor_approx-prefix(a, d, t, c, b))), tail)
                    self.assertEqual(row["first_period_without_service_after_refusal"], t+1)

    def test_exact_fair_and_alternating_witnesses(self):
        r = report()
        fair = r["cases"]["fair_role_reset"]["witnesses"]
        self.assertEqual([p["gain_from_honoring"] for p in fair], [3800, 0, -1900, -2850])
        alt = r["cases"]["alternating_roles"]["witnesses"]
        # At t=1 receive at d; at t=2 add a discounted donor cost.
        self.assertEqual(alt[1]["refusal_value"], F(11, 20)*19000)
        self.assertEqual(alt[2]["refusal_value"], F(11, 20)*19000-F(11, 20)**2*3800)
        self.assertLess(alt[1]["gain_from_honoring"], 0)
        self.assertGreater(alt[2]["gain_from_honoring"], 0)
        path = Path(__file__).resolve().parents[2] / "validation/reciprocal_service_grace/report.json"
        self.assertEqual(path.read_text(), json.dumps(r, indent=2, sort_keys=True, default=str) + "\n")

    def test_timing_and_exact_arithmetic_domain(self):
        for t in (-1, True, 1.0, "2"):
            with self.subTest(t=t), self.assertRaises(ValueError):
                compare(F(1, 2), F(1, 2), t)
        for a, d in ((0, 1), (F(-1, 2), F(1, 2)), (F(1, 2), 0.5)):
            with self.subTest(a=a, d=d), self.assertRaises(ValueError):
                compare(a, d, 2)
        self.assertEqual(compare(F(1, 2), 0, 2)["gain_from_honoring"], -3800)
