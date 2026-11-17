"""Synthetic exact optimization tests; radii are not confidence levels."""
from fractions import Fraction as F
from itertools import product
import unittest
from empirical.residential_mobility.tv_robustness import maximize


def simplex(n, total):
    if n == 1:
        yield (total,)
    else:
        for first in range(total + 1):
            for rest in simplex(n - 1, total - first):
                yield (first,) + rest


def tv(a, b):
    return sum(abs(a[c] - b[c]) for c in a) / 2


def objective(p, values):
    return sum(p[c] * values[c] for c in p)


class TVRobustnessTests(unittest.TestCase):
    def test_exhaustive_three_category_grid(self):
        # All 15 centers, 5 radii and 27 payoff vectors: 2,025 problems.
        points = [dict(enumerate(F(x, 4) for x in xs)) for xs in simplex(3, 4)]
        for center in points:
            for numerator in range(5):
                radius = F(numerator, 4)
                feasible = [p for p in points if tv(p, center) <= radius]
                for coefficients in product((-1, 0, 1), repeat=3):
                    values = dict(enumerate(coefficients))
                    result = maximize(center, values, radius)
                    self.assertEqual(sum(result.values()), 1)
                    self.assertTrue(all(x >= 0 for x in result.values()))
                    self.assertLessEqual(tv(result, center), radius)
                    self.assertEqual(objective(result, values),
                                     max(objective(p, values) for p in feasible))

    def test_exact_fractional_objective_and_nonmutation(self):
        center = {'a': F(1, 7), 'b': F(2, 7), 'c': F(4, 7)}
        values = {'a': F(5, 13), 'b': F(-3, 11), 'c': F(2, 17)}
        before, before_values = dict(center), dict(values)
        result = maximize(center, values, F(1, 3))
        self.assertEqual(result, {'a': F(10, 21), 'b': F(0), 'c': F(11, 21)})
        self.assertEqual(tv(result, center), F(1, 3))
        self.assertEqual(center, before)
        self.assertEqual(values, before_values)
        self.assertTrue(all(type(x) is F for x in result.values()))

    def test_radius_endpoints_and_singleton(self):
        center = {'a': F(1, 3), 'b': F(2, 3)}
        self.assertEqual(maximize(center, {'a': -2, 'b': -3}, 0), center)
        self.assertEqual(maximize(center, {'a': -2, 'b': -3}, 1), {'a': F(1), 'b': F(0)})
        self.assertEqual(maximize({'only': 1}, {'only': 42}, 1), {'only': F(1)})

    def test_ties_do_not_consume_budget(self):
        center = {'a': F(1, 4), 'b': F(1, 4), 'c': F(1, 2)}
        self.assertEqual(maximize(center, {'a': 5, 'b': 5, 'c': 5}, 1), center)
        result = maximize(center, {'a': 5, 'b': 5, 'c': 0}, 1)
        self.assertEqual(result, {'a': F(3, 4), 'b': F(1, 4), 'c': F(0)})
        self.assertEqual(tv(result, center), F(1, 2))

    def test_invalid_inputs(self):
        valid_center, valid_values = {'a': F(1)}, {'a': F(0)}
        cases = [({}, {}, 0), ([], {}, 0), ({'a': 1}, {'b': 0}, 0),
                 ({'a': -1, 'b': 2}, {'a': 0, 'b': 1}, 0),
                 ({'a': F(1, 2)}, valid_values, 0),
                 (valid_center, valid_values, F(-1, 2)),
                 (valid_center, valid_values, F(3, 2))]
        for bad in (True, 1.0, float('nan'), float('inf'), '1', None):
            cases.extend([({'a': bad}, valid_values, 0),
                          (valid_center, {'a': bad}, 0),
                          (valid_center, valid_values, bad)])
        for args in cases:
            with self.subTest(args=args), self.assertRaises(ValueError):
                maximize(*args)
