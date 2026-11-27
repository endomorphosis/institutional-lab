import json
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from empirical.regional_tax_base.levy_discipline_horizon import (
    assess, first_strict_overtake, report, tail_weight,
)


class LevyDisciplineHorizonTests(unittest.TestCase):
    def test_reversal_boundaries_and_bounded_search(self):
        r = report()
        a, b, g = (r[x] for x in ("transient_first_gap", "durable_first_gap",
                                  "durable_stationary_tail_gap"))
        expected = {"0.95": None, "0.97": 118, "0.98": 52, "0.99": 39, "1": 33}
        for q, first in expected.items():
            self.assertEqual(first_strict_overtake(a, b, g, q, 256), first)
            if first:
                self.assertIsNone(first_strict_overtake(a, b, g, q, first-1))
                self.assertEqual(first_strict_overtake(a, b, g, q, first), first)
        s = r["infinite_horizon_rank_switch_discount"]
        self.assertEqual(b+g*tail_weight(s, None), a)
        self.assertLess(b+g*tail_weight(".95", None), a)
        self.assertGreater(b+g*tail_weight(".97", None), a)

    def test_private_choices_and_sharp_corners(self):
        r = report()["private_choices"]
        for key, expected in (
            ("30_periods_at_99pct_unit_exposure", "strict_deviation"),
            ("45_periods_at_99pct_unit_exposure", "strict_restraint"),
            ("45_periods_at_99pct_zero_exposure", "strict_deviation"),
            ("45_periods_at_99pct_exposure_uncertain_80_to_100pct", "parameter_dependent"),
        ):
            self.assertEqual(r[key]["Brooklyn Center"]["outcome"], expected)
            self.assertEqual(r[key]["Minneapolis"]["outcome"], "strict_deviation")
        x = assess(5, 3, (0, 1), 2, (0, 1), 8)
        self.assertEqual(x["deviation_advantage_bounds"], (0, 8))
        self.assertEqual(x["outcome"], "weak_deviation")
        self.assertEqual(assess(5, 3, (1, 1), 2, (1, 1), 8)["outcome"], "tie")

    def test_direct_sum_and_exhaustive_first_crossing_oracle(self):
        for q, h in product((0, F(1, 3), F(3, 4), F(9, 10), 1), range(1, 31)):
            self.assertEqual(tail_weight(q, h), sum(F(q)**i for i in range(1, h)))
        for a, b, g, q in product(range(6), range(4), range(3), (0, F(1, 3), F(3, 4), 1)):
            w = F(b)
            expected = None
            for idx in range(10):
                if w > a:
                    expected = idx+1
                    break
                w += g*F(q)**(idx+1)
            self.assertEqual(first_strict_overtake(a, b, g, q, 10), expected)

    def test_validation(self):
        for inputs in ((1, None), (1, 0), (1, True), (F(-1, 2), 4), (2, 3)):
            with self.assertRaises(ValueError):
                tail_weight(*inputs)
        for invalid in (0, None, True):
            with self.assertRaises(ValueError):
                first_strict_overtake(1, 0, 1, ".5", invalid)

    def test_report_matches(self):
        path = Path(__file__).parents[1] / "regional_tax_base" / "levy_discipline_horizon_report.json"
        self.assertEqual(json.loads(path.read_text()), json.loads(json.dumps(report(), default=str)))


if __name__ == "__main__":
    unittest.main()
