import itertools
import unittest
from fractions import Fraction as F

from empirical.regional_tax_base.levy_exposure_horizon import evaluate, report, sharp_bounds


class ExposureHorizonTests(unittest.TestCase):
    def test_discounted_choice_reversal_equal_undiscounted_loss(self):
        r = report()
        a, b = (r["cases"][k] for k in ("guaranteed", "endpoint_lottery"))
        self.assertEqual(a["mean_horizon"], b["mean_horizon"])
        self.assertEqual(a["mean_horizon"], 45)
        self.assertEqual(a["undiscounted_expected_private_loss"], b["undiscounted_expected_private_loss"])
        self.assertEqual(a["outcome"], "strict_restraint")
        self.assertEqual(b["outcome"], "strict_deviation")
        self.assertEqual(round(a["expected_private_loss"], 2), F("3016111.55"))
        self.assertEqual(round(b["expected_private_loss"], 2), F("2552822.85"))

    def test_exact_sharp_bounds_against_all_five_draw_multisets(self):
        # Independently enumerate the loss via survival probabilities, not
        # the geometric formula used by evaluate().
        for ls in itertools.combinations_with_replacement(range(2, 8), 5):
            m = F(sum(ls), len(ls))
            for q in (F(0), F(2, 3), F(1)):
                b, g, k = 17, 5, F(3, 4)
                actual = k*(b+g*sum(q**t*F(sum(h > t for h in ls), len(ls))
                                     for t in range(1, 7)))
                answer = sharp_bounds(b, g, q, k, 2, m, 7)
                a, z = answer["loss_bounds"]
                self.assertLessEqual(a, actual)
                self.assertLessEqual(actual, z)
                for label, expected in (("lower", a), ("upper", z)):
                    pmf = answer[label+"_attained_at"]
                    evaluated = evaluate(b, g, q, k, pmf)
                    self.assertEqual(evaluated["mean_horizon"], m)
                    self.assertEqual(evaluated["expected_private_loss"], expected)

    def test_fractional_mean_and_degenerate_support(self):
        ans = sharp_bounds(10, 5, ".8", 1, 2, F(7, 2), 6)
        self.assertEqual(ans["lower_attained_at"], [(2, F(5, 8)), (6, F(3, 8))])
        self.assertEqual(ans["upper_attained_at"], [(3, F(1, 2)), (4, F(1, 2))])
        self.assertLess(*ans["loss_bounds"])
        self.assertEqual(sharp_bounds(10, 5, 1, 1, 2, 2, 2)["loss_bounds"], [15, 15])
        self.assertEqual(sharp_bounds(10, 5, ".8", 0, 2, 3, 6)["loss_bounds"], [0, 0])
        self.assertEqual(sharp_bounds(10, 0, ".8", 1, 2, 3, 6)["loss_bounds"], [10, 10])

    def test_invalid_distributions_or_inputs(self):
        for pmf in ([], [(1, 0)], [(0, 1)], [(True, 1)], [(2, "-.25"), (3, "1.25")],
                    [(1, "0.75"), (2, "0.75")]):
            with self.assertRaises(ValueError):
                evaluate(10, 5, ".8", 1, pmf)
        for args in ((10, 5, "1.1", 1, 1, 4, 6), (10, 5, ".8", -1, 1, 4, 6),
                     (10, 5, ".8", 1, 4, 3, 6), (10, 5, ".8", 1, 7, 6, 5)):
            with self.assertRaises(ValueError):
                sharp_bounds(*args)
