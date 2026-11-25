from fractions import Fraction as F
from itertools import product
import unittest

from empirical.brazil_election_disclosure.replay import (
    ANCHORS, COLUMNS, anchored_se, combined_gradient, point_and_rounding, report,
    se_bounds_from_diagonal, weights,
)


class BrazilDisclosureTests(unittest.TestCase):
    def test_published_cell_arithmetic(self):
        full = COLUMNS["full"]["b"]
        limited = COLUMNS["at_most_five"]["b"]
        self.assertEqual(point_and_rounding(weights(0, 1), full)[0], F("0.170"))
        self.assertEqual(point_and_rounding(weights(3, 1), full)[0], F("-0.163"))
        self.assertEqual(point_and_rounding(weights(3, 0), full)[0], F("-0.038"))
        self.assertEqual(point_and_rounding(weights(3, 1), limited)[0], F("-0.287"))

    def test_rounding_envelope_matches_corners(self):
        coefficients = COLUMNS["full"]["b"]
        for v, r in product(range(4), (0, 1)):
            w = weights(v, r)
            values = [sum(t * (F(x, 1000) + e * F(1, 2000))
                          for t, x, e in zip(w, coefficients, signs, strict=True))
                      for signs in product((-1, 1), repeat=4)]
            self.assertEqual(point_and_rounding(w, coefficients)[1], (min(values), max(values)))

    def test_sign_switch_survives_rounding_not_inferred_for_population(self):
        for sample in report()["panels"].values():
            cells = {(r["am_stations"], r["reported_violations"]): r for r in sample["effects"]}
            self.assertGreater(cells[1, 1]["printed_coefficient_rounding"][0], 0)
            self.assertLess(cells[1, 2]["printed_coefficient_rounding"][1], 0)
            self.assertGreater(cells[1, 0]["penalties_only_minimum_point_gap"], 0)
            self.assertEqual(cells[1, 3]["penalties_only_minimum_point_gap"], 0)

    def test_SE_envelope_no_assumed_independence(self):
        lo, hi = se_bounds_from_diagonal((0, 3, 0, 3), (91, 38, 99, 45))
        self.assertEqual((lo, hi), (F("0.018"), F("0.252")))

    def test_F_anchors_and_conservative_difference_envelope(self):
        rows = [anchored_se(*r) for r in ANCHORS]
        self.assertEqual(rows[0]["point_interval_reconciling_table_and_prose"],
                         (F("0.169"), F("0.171")))
        self.assertEqual(rows[1]["point_interval_reconciling_table_and_prose"],
                         (F("-0.1615"), F("-0.1605")))
        self.assertAlmostEqual(rows[0]["se_approx_from_prose_and_f"], .1)
        results = combined_gradient(rows)
        self.assertLess(results["paired_se_bounds"][1], .2)
        self.assertGreater(results["paired_se_bounds"][1], .19)
        lo, hi = results["outer_normal_95_envelope_not_an_estimated_ci"]
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)

    def test_incompatibility_is_rejected(self):
        with self.assertRaises(ValueError):
            weights(-1, 1)
        with self.assertRaisesRegex(ValueError, "Inconsistent"):
            anchored_se("full", 3, 1, F("0.17"), F("0.005"), F("2.81"), 324)
