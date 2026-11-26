from decimal import Decimal as D
from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from empirical.regional_tax_base import lagged_local_rate as r


class LaggedLocalRateTest(unittest.TestCase):
    def test_closed_form_independent_of_iteration(self):
        for dist in (0, 20, 50, 100, 150):
            for start in (F(1, 4), F(1, 2), F(7, 10)):
                expected = F(100, 100+dist)
                self.assertEqual(r.fixed_point(100, 100, dist), expected)
                x = r.path(100, 100, [dist]*8, start)
                for step, rate in enumerate(x["rates"]):
                    self.assertEqual(rate, expected+(start-expected)*F(-dist, 100)**step)
                negatives = [i for i, rate in enumerate(x["rates"]) if rate < 0]
                self.assertEqual(negatives, [] if x["first_negative_step"] is None
                                 else [len(x["rates"])-1])
                if negatives:
                    self.assertEqual(x["first_negative_step"], negatives[0])

    def test_one_year_shock_reverses_and_boundaries(self):
        d = r.report()
        house = d["house_hypothetical_plus_frozen_input_extensions"]
        self.assertEqual(house["baseline"]["rates"][:3], [F(".35"), F(".337"), F(".33934")])
        self.assertEqual(house["fixed_point"], F(20, 59))
        self.assertEqual(house["shock_minus_baseline_rate_path"][:3],
                         [0, F(".0105"), F("-.00189")])
        two_cycle = d["synthetic_boundary_checks"]["equal_capacity_ratio"]["rates"]
        self.assertEqual(two_cycle, [F(".6"), F(".4"), F(".6"), F(".4"), F(".6")])
        infeasible = d["synthetic_boundary_checks"]["above_one_can_become_infeasible"]
        self.assertEqual(infeasible["first_negative_step"], 5)
        self.assertEqual(infeasible["rates"][-1], F(-23, 64))

    def test_static_rate_replay_at_printed_precision(self):
        rows = r.maple_plain()
        for year, base, local in ((2024, 3440545, 1559320), (2025, 3179203, 1700225),
                                  (2026, 3194288, 1811011)):
            row = rows[year]
            self.assertEqual((row["taxable_capacity"], row["residual_levy"]), (base, local))
            self.assertEqual((D(local)*100/D(base)).quantize(D(".001")),
                             D(row["city_rate_percent_printed"]))

    def test_guards_and_exact_replay(self):
        for args in ((1, 0, [1], 0), (1, 1, [-1], 0), (1, 1, [0], -1)):
            with self.assertRaises(ValueError):
                r.path(*args)
        expected = json.dumps(r.report(), indent=1, sort_keys=True, default=str) + "\n"
        self.assertEqual(Path(r.__file__).with_name("lagged_local_rate_report.json").read_text(),
                         expected)
