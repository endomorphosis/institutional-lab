import itertools
import unittest
from fractions import Fraction as F

from empirical.regional_tax_base.parcel_selective_reimbursement import compare
from empirical.regional_tax_base.same_roll_levy_bounds import bounds, city_imposed, report, witnesses


class SameRollLevyBoundsTests(unittest.TestCase):
    def test_matched_endpoint_populations(self):
        # Includes zero total, zero retention, zero uplift, and rival floors.
        for a, b, g, t, r in itertools.product(range(1, 4), range(1, 4), range(6), range(6), range(4)):
            if a > b or t > g:
                continue
            lo, hi = bounds(a, b, g, t, r)["old_rate_imposed"]
            w = witnesses(a, b, g, t, r)
            for key, target in (("min_old_bills", lo), ("max_old_bills", hi)):
                rows = w[key]
                self.assertEqual(sum(x["new_extended"] for x in rows), g)
                self.assertEqual(sum(x["new_imposed"] for x in rows), t)
                self.assertEqual(sum(x["old_imposed"] for x in rows), target)

    def test_two_parcel_grid_against_prior_claims_replay(self):
        for a, b, h1, h2, r1, r2, floor in itertools.product(
            (1, 2, 3), (3, 5), range(7), range(7), (0, 1, 3), (0, 2, 4), (0, 1)
        ):
            if min(r1, r2) < floor:
                continue
            old = new = 0
            for v, h, r in ((1, h1, r1), (2, h2, r2)):
                row = compare(h, (a*v, r*v), (b-a)*v, (0,))
                old += row["old_assessments"][0]
                new += row["new_assessments"][0]
                self.assertEqual(row["old_assessments"][0], city_imposed(a, v, r, h))
                self.assertEqual(row["new_assessments"][0], city_imposed(b, v, r, h))
            lo, hi = bounds(a, b, 3*b, new, floor)["old_rate_imposed"]
            self.assertLessEqual(lo, old)
            self.assertLessEqual(old, hi)

    def test_report_tracks_observations_and_calibration_separately(self):
        r = report()
        for row in r["published_roll_rows"]:
            self.assertEqual(F(row["extended"]) - F(row["imposed"]), F(row["measure_5_compression"]))
        self.assertEqual(r["observed_imposed_difference_not_a_rate_effect"], F("34261964.90"))
        low, high = r["frozen_current_roll_rate_only_bounds"]["city_assessment_increase"]
        self.assertEqual((round(low), round(high)), (3611473, 36486854))
        sensitivity = r["assessed_value_normalization_sensitivity"]
        self.assertEqual(sensitivity["published_extended_less_rate_times_av"], F("31.526998"))
        self.assertLess(abs(low - sensitivity["bounds_using_rate_times_av"]["city_assessment_increase"][0]), 22)
        self.assertGreater(r["illustrative_uniform_rival_floor_not_established"]["city_assessment_increase"][0], low)

    def test_invalid_inputs(self):
        for args in ((0, 1, 4, 2), (2, 1, 4, 2), (1, 2, -4, 2), (1, 2, 4, -2),
                     (1, 2, 4, 5), (1, 2, 4, 2, -1)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                bounds(*args)
        with self.assertRaises(TypeError):
            bounds(1.2, 2, 4, 2)
        with self.assertRaises(ValueError):
            city_imposed(1, -1, 2, 1)
