from fractions import Fraction as Q
import json
import unittest

from empirical.irs_county_mobility.exposure_frontier import (
    HERE, choice, evaluate, interval, synthetic_nonfocal_mass, threshold,
)


class ExposureFrontierTests(unittest.TestCase):
    def test_boundary_cases(self):
        self.assertEqual(interval(10, 2, (2, 3), 1, 0, 0), (10, 10))
        self.assertEqual(interval(10, 2, (2, 3), 1, 1, 1), (2, 4))
        self.assertEqual(interval(10, 2, (2, 3), 1, 1, 0), (4, 6))

    def test_cutoffs_are_strict_and_ordered_when_inside_domain(self):
        t = threshold(14, 2, (8, 12), 2, Q(1, 2))
        low, high = t["extract_if_coverage_below"], t["reform_if_coverage_above"]
        self.assertEqual((low, high), (Q(1, 2), Q(3, 4)))
        b = lambda c: interval(14, 2, (8, 12), 2, c, Q(1, 2))
        self.assertEqual(choice(b(Q(1, 4))), "extract")
        self.assertEqual(choice(b(Q(7, 8))), "reform")
        self.assertEqual(b(low)[0], 0)
        self.assertEqual(b(high)[1], 0)
        self.assertEqual(choice(b(low)), "sign_not_certified")
        self.assertEqual(choice(b(high)), "sign_not_certified")

    def test_raw_cutoffs_are_not_clamped(self):
        x = threshold(-1, 2, (3, 4), 1, 0)
        self.assertLess(x["reform_if_coverage_above"], 0)
        x = threshold(20, 2, (3, 4), 1, 1)
        self.assertGreater(x["extract_if_coverage_below"], 1)

    def test_anonymous_finite_row_matches_response(self):
        a, k = 47, Q(3, 4)
        for u in (Q(0), Q(1, 100), Q(1, 2), Q(99, 100)):
            d = synthetic_nonfocal_mass(a, k, u)
            self.assertEqual(a - (a+d)*k*a/(d+k*a), u*(1-k)*a)
        self.assertIsNone(synthetic_nonfocal_mass(a, k, 1))
        self.assertEqual(synthetic_nonfocal_mass(0, k, 1), 0)

    def test_reject_inexact_or_invalid_shares(self):
        for c in (True, Q(-1, 4), .5, Q(5, 4)):
            with self.assertRaises(ValueError):
                interval(1, 2, (1, 3), 4, c, 0)
        with self.assertRaises(ValueError):
            threshold(1.0, 2, (1, 3), 4, 0)
        with self.assertRaises(ValueError):
            synthetic_nonfocal_mass(1, .5, 1)

    def test_report_reproduces_and_contains_paired_witnesses(self):
        r = json.loads(json.dumps(evaluate(), default=str))
        self.assertEqual(r, json.loads((HERE/"exposure_frontier.json").read_text()))
        subset = {(w["focal"], w["scenario"]): w["choice"] for w in r["witnesses"]}
        self.assertEqual(subset["41067", "moderate_finite_unresolved_response"], "extract")
        self.assertEqual(subset["41067", "strong_finite_unresolved_response"], "reform")
        self.assertEqual(subset["41051", "half_coverage_strong_finite_response"], "extract")
