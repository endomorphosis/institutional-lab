from fractions import Fraction as F
import unittest

from validation.wait_deadline_bounds.assay import bounds, law, report


class TestWaitDeadlineBounds(unittest.TestCase):
    def test_exact_bounds(self):
        states = report()["scenarios"]
        self.assertEqual((states[2]["strict_infimum_cdf"], states[2]["attained_maximum_cdf"]),
                         (F(1251, 5000), F(9297, 10000)))
        self.assertEqual((states[3]["strict_infimum_cdf"], states[3]["attained_maximum_cdf"]),
                         (F(6803, 30000), F(69297, 70000)))

    def test_laws_match_moments_and_approach_infimum(self):
        r = report()
        for row in r["scenarios"]:
            hi, lo = row["attained_maximum_cdf"], row["strict_infimum_cdf"]
            max_row = row["maximum_witness"]
            self.assertEqual(max_row["cdf_at_deadline"], hi)
            near = row["near_infimum_witnesses"]
            levels = [x["cdf_at_deadline"] for x in near]
            self.assertTrue(hi >= levels[0] > levels[1] > levels[2] > lo)
            self.assertLess(levels[2] - lo, F(1, 1000))
            for witness in (max_row, *near):
                points = witness["years_and_mass"]
                self.assertEqual(sum(p for _, p in points), 1)
                self.assertTrue(all(0 <= t <= row["assumed_max_wait_years"] and p >= 0
                                    for t, p in points))
                self.assertEqual(witness["mean"], r["mean_years"])
                self.assertEqual(witness["second_moment"], r["second_moment_years_squared"])

    def test_quadratic_certificates_on_dense_grid(self):
        r = report()
        d = r["deadline_years"]
        for row in r["scenarios"]:
            u = row["assumed_max_wait_years"]
            for i in range(1001):
                x = u*i/1000
                tail = int(x > d)
                self.assertLessEqual(x*(x-d), u*(u-d)*tail)
                self.assertLessEqual(x*x-(u+d)*x + u*d*tail, 0)

    def test_deterrence_identification_changes_with_support(self):
        r = report()
        self.assertEqual(r["mechanism_strict_timely_probability_cutoff"], F(31, 35))
        self.assertEqual([x["strict_deterrence_possible"] for x in r["scenarios"]],
                         [False, True, True, True])
        self.assertFalse(any(x["strict_deterrence_guaranteed"] for x in r["scenarios"]))

    def test_invalid_regime_or_negative_masses(self):
        with self.assertRaises(ValueError):
            bounds(F(239, 100), F(7873, 1000), 3, 3)
        with self.assertRaises(ValueError):
            law(F(239, 100), F(7873, 1000), F(7, 2), 5)
