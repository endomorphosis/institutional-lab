"""Synthetic exact-optimization tests, not estimates of survey uncertainty."""
from fractions import Fraction as F
from itertools import product
import unittest
from empirical.residential_mobility.budget_solver import minimum_budget


def vertex_oracle(segments, required):
    """Enumerate vertices of the gain hyperplane intersected with a box.

    At a minimizing vertex all but at most one allocation are at box endpoints.
    This oracle neither sorts nor implements the production greedy algorithm.
    """
    if required == 0:
        return F(0)
    candidates = []
    for free, (capacity, slope) in enumerate(segments):
        if not slope:
            continue
        others = [i for i in range(len(segments)) if i != free]
        for endpoints in product((0, 1), repeat=len(others)):
            values = {i: segments[i][0]*end for i, end in zip(others, endpoints)}
            amount = (required-sum(values[i]*segments[i][1] for i in others))/slope
            if 0 <= amount <= capacity:
                candidates.append(sum(values.values())+amount)
    return min(candidates) if candidates else None


class BudgetSolverTests(unittest.TestCase):
    def test_exhaustive_vertex_oracle(self):
        for capacities in product((F(0), F(1, 2), F(1)), repeat=3):
            for slopes in product((F(0), F(1), F(2)), repeat=3):
                segments = list(zip(capacities, slopes))
                for required in (F(i, 2) for i in range(7)):
                    expected = vertex_oracle(segments, required)
                    result = minimum_budget(segments, required)
                    self.assertEqual(None if result is None else result['budget'], expected)
                    if result is not None:
                        xs = result['allocations']
                        self.assertEqual(len(xs), 3)
                        self.assertTrue(all(type(x) is F for x in xs))
                        self.assertTrue(all(0 <= x <= cap for x, cap in zip(xs, capacities)))
                        self.assertEqual(sum(x*s for x, s in zip(xs, slopes)), required)
                        self.assertEqual(sum(xs), result['budget'])

    def test_fractional_result_and_original_order(self):
        self.assertEqual(minimum_budget([(2, 1), (F(1, 2), 3)], 2),
                         {'budget': F(1), 'allocations': [F(1, 2), F(1, 2)]})
        self.assertEqual(minimum_budget([(2, 3)], 1),
                         {'budget': F(1, 3), 'allocations': [F(1, 3)]})

    def test_zero_empty_and_unattainable(self):
        self.assertEqual(minimum_budget([], 0), {'budget': F(0), 'allocations': []})
        self.assertIsNone(minimum_budget([], 1))
        self.assertIsNone(minimum_budget([(10, 0)], F(1, 10)))
        self.assertIsNone(minimum_budget([(0, 100), (1, 2)], 3))
        self.assertEqual(minimum_budget([(10, 0), (0, 3)], 0),
                         {'budget': F(0), 'allocations': [F(0), F(0)]})

    def test_ties_and_nonmutation(self):
        segments = [[1, 2], [2, 2], [99, 0]]
        before = [list(s) for s in segments]
        self.assertEqual(minimum_budget(segments, 3),
                         {'budget': F(3, 2), 'allocations': [F(1), F(1, 2), F(0)]})
        self.assertEqual(segments, before)

    def test_invalid_inputs_even_for_zero_gain(self):
        for required in (True, False, 0., -1, '1', None):
            with self.subTest(required=required), self.assertRaises(ValueError):
                minimum_budget([], required)
        for segments in (None, {}, '12', iter([]), [(1,)], [(1, 2, 3)],
                         [None], [True], [(True, 1)], [(1, False)],
                         [(1., 2)], [(1, float('nan'))], [(-1, 1)], [(1, -1)]):
            with self.subTest(segments=segments), self.assertRaises(ValueError):
                minimum_budget(segments, 0)
