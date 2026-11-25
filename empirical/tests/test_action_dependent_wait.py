from fractions import Fraction as F
import json
from pathlib import Path
import unittest

from validation.action_dependent_wait import assay


class ActionDependentWaitTests(unittest.TestCase):
    def test_diagonal_and_four_year_band(self):
        self.assertEqual(F(assay.CUTOFF, assay.score(1, 1)), F(31, 35))
        four = assay.report()["scenarios"][0]
        self.assertEqual(four["same_law_p_one_upper_score"], F(23079, 800))
        self.assertLess(four["same_law_p_one_upper_score"], 31)
        band = four["action_specific_p_one_score_interval"]
        self.assertEqual((band["infimum"], band["supremum"]), (-F(2359, 96), F(50071, 800)))
        self.assertTrue(band["strict_deterrence_possible"])
        self.assertFalse(band["strict_deterrence_guaranteed"])
        self.assertFalse(band["infimum_attained"] or band["supremum_attained"])

    def test_swap_matches_moments_and_reverses_decision(self):
        swap = assay.report()["four_year_swap_at_p_one"]
        for law in swap["same_moment_laws"].values():
            points = law["years_and_mass"]
            self.assertEqual(sum(m for _, m in points), 1)
            self.assertTrue(all(0 <= x <= 4 and m >= 0 for x, m in points))
            self.assertEqual(sum(x*m for x, m in points), F(239, 100))
            self.assertEqual(sum(x*x*m for x, m in points), F(7873, 1000))
            self.assertEqual(sum(m for x, m in points if x <= 3), law["cdf_at_deadline"])
        self.assertEqual(swap["score_if_split_has_higher_probability"], F(150256323, 2400800))
        self.assertEqual(swap["score_if_lawful_has_higher_probability"], -F(29491987, 1200400))
        self.assertGreater(swap["score_if_split_has_higher_probability"], 31)
        self.assertLess(swap["score_if_lawful_has_higher_probability"], 31)

    def test_strict_endpoint_and_zero_placement(self):
        high = F(31, 95)
        guarantee = assay.score_interval(0, 1, (0, 1), (high, 1))
        self.assertEqual(guarantee["infimum"], 31)
        self.assertTrue(guarantee["strict_deterrence_guaranteed"])
        self.assertFalse(guarantee["infimum_attained"])
        for lawful in (0, 1):
            at_limit = assay.score_interval(lawful, 1, (0, 1), (0, high))
            self.assertEqual(at_limit["supremum"], 31)
            self.assertEqual(at_limit["supremum_attained"], lawful == 0)
            self.assertFalse(at_limit["strict_deterrence_possible"])
        zero = assay.score_interval(0, 0, (0, 1), (0, 1))
        self.assertEqual((zero["infimum"], zero["supremum"]), (0, 0))
        self.assertTrue(zero["infimum_attained"] and zero["supremum_attained"])

    def test_report_and_validation(self):
        path = Path(assay.__file__).with_name("report.json")
        self.assertEqual(json.loads(path.read_text()), json.loads(json.dumps(assay.report(), default=str)))
        for args in ((0, 2, (0, 1), (0, 1)), (1, 1, (1, 1), (0, 1)), (1, 1, (0, 1), (-1, 1))):
            with self.subTest(args=args), self.assertRaises(ValueError):
                assay.score_interval(*args)
