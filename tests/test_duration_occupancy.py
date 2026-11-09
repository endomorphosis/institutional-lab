from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations, product
import json
import unittest

from institutional_lab.duration_occupancy import duration_occupancy_distribution
from institutional_lab.prevalent_duration_labor import prevalent_duration_labor


IDENTITY = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
A = ((F(1, 2), F(1, 3), F(1, 6)),
     (F(1, 4), F(1, 2), F(1, 4)),
     (F(1, 3), F(1, 3), F(1, 3)))
B = ((F(1, 4), F(1, 4), F(1, 2)),
     (F(1, 2), F(1, 4), F(1, 4)),
     (F(1, 2), 0, F(1, 2)))


def law(result):
    return {tuple(row['state_periods']): F(row['mass'])
            for row in result['occupancy_distribution']}


def enumerate_paths(origin, weights, matrices, horizon):
    """Independent oracle enumerating complete paths, not propagated count states."""
    distribution = {}
    endpoint = [F(0)] * 3
    for initial_age, weight in enumerate(weights, 1):
        for tail in product(range(3), repeat=horizon):
            path = (origin,) + tail
            age, probability = initial_age, weight
            for source, destination in zip(path, path[1:]):
                probability *= matrices[age - 1][source][destination]
                age = age + 1 if source == destination else 1
            counts = tuple(path[:-1].count(state) for state in range(3))
            distribution[counts] = distribution.get(counts, F(0)) + probability
            endpoint[path[-1]] += probability
    return {key: value for key, value in distribution.items() if value}, endpoint


class DurationOccupancyTests(unittest.TestCase):
    def assert_moments_and_tails(self, out, expected):
        means = [sum(counts[i] * p for counts, p in expected.items()) for i in range(3)]
        self.assertEqual(list(map(F, out['expected_state_periods'])), means)
        covariance = [[sum((counts[i] - means[i]) * (counts[j] - means[j]) * p
                           for counts, p in expected.items())
                       for j in range(3)] for i in range(3)]
        self.assertEqual([list(map(F, row)) for row in out['state_period_covariance']], covariance)
        tails = [[sum(p for counts, p in expected.items() if counts[i] >= k)
                  for k in range(out['horizon'] + 1)] for i in range(3)]
        self.assertEqual([list(map(F, row)) for row in out['probability_at_least_state_periods']], tails)
        for i in range(3):
            self.assertEqual(sum(tails[i][1:]), means[i])
            self.assertEqual(sum(covariance[i]), 0)
            self.assertGreaterEqual(covariance[i][i], 0)
            self.assertEqual(tails[i][0], 1)
            self.assertTrue(all(a >= b for a, b in zip(tails[i], tails[i][1:])))

    def test_full_paths_all_origins_ages_and_short_horizons(self):
        matrices = (A, B, A, B, A, B, A)
        for origin in range(3):
            for weights in ((1,), (F(1, 4), F(1, 2), F(1, 4)), (0, 1)):
                for horizon in range(5):
                    with self.subTest(origin=origin, weights=weights, horizon=horizon):
                        out = duration_occupancy_distribution('EUN'[origin], weights, matrices, horizon)
                        expected, endpoint = enumerate_paths(origin, weights, matrices, horizon)
                        self.assertEqual(law(out), expected)
                        self.assertEqual(list(map(F, out['endpoint_shares'])), endpoint)
                        self.assert_moments_and_tails(out, expected)

    def test_same_mean_can_hide_different_cumulative_risk(self):
        # Either U,U,U or U,E,E, each with probability one-half.
        first = ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
        mixed = duration_occupancy_distribution('U', (1,), (first, IDENTITY, IDENTITY), 3)
        # Deterministic U,E,U: returns count toward cumulative occupancy.
        alternation = ((0, 1, 0), (1, 0, 0), (0, 0, 1))
        fixed = duration_occupancy_distribution('U', (1,), (alternation,) * 3, 3)
        self.assertEqual(mixed['expected_state_periods'], fixed['expected_state_periods'])
        self.assertEqual(mixed['expected_state_periods'], ['1', '2', '0'])
        self.assertEqual(law(mixed), {(2, 1, 0): F(1, 2), (0, 3, 0): F(1, 2)})
        self.assertEqual(law(fixed), {(1, 2, 0): F(1)})
        self.assertEqual(mixed['state_period_covariance'][1][1], '1')
        self.assertEqual(fixed['state_period_covariance'][1][1], '0')
        self.assertEqual(mixed['probability_at_least_state_periods'][1][3], '1/2')
        self.assertEqual(fixed['probability_at_least_state_periods'][1][3], '0')

    def test_initial_period_included_and_endpoint_excluded(self):
        cycle = ((0, 0, 1), (1, 0, 0), (0, 1, 0))
        one = duration_occupancy_distribution('U', (1,), (cycle,), 1)
        self.assertEqual(law(one), {(0, 1, 0): F(1)})
        self.assertEqual(one['endpoint_shares'], ['1', '0', '0'])
        four = duration_occupancy_distribution('U', (1,), (cycle,) * 4, 4)
        self.assertEqual(law(four), {(1, 2, 1): F(1)})

    def test_zero_horizon_needs_no_matrices_or_elapsed_period_counts(self):
        for state in 'EUN':
            out = duration_occupancy_distribution(state, (0,) * 11 + (1,), (), 0)
            self.assertEqual(law(out), {(0, 0, 0): F(1)})
            self.assertEqual(out['expected_state_periods'], ['0'] * 3)
            self.assertEqual(out['state_period_covariance'], [['0'] * 3] * 3)
            self.assertEqual(out['probability_at_least_state_periods'], [['1']] * 3)
            self.assertEqual(out['endpoint_shares'], [str(int(s == state)) for s in 'EUN'])

    def test_maximum_horizon_and_initial_ages_match_existing_means(self):
        for state in 'EUN':
            weights = (F(1, 12),) * 12
            matrices = (A, B) * 11 + (A,)
            out = duration_occupancy_distribution(state, weights, matrices, 12)
            existing = prevalent_duration_labor(state, weights, matrices, 12)
            self.assertEqual(out['expected_state_periods'], existing['expected_state_periods'])
            self.assertEqual(out['endpoint_shares'], existing['endpoint_shares'])
            self.assertEqual(sum(law(out).values()), 1)
            self.assertTrue(all(sum(counts) == 12 for counts in law(out)))
            self.assert_moments_and_tails(out, law(out))

    def test_absorbing_state_and_trailing_zero_ages(self):
        for state in 'EUN':
            out = duration_occupancy_distribution(state, (1,) + (0,) * 11, (IDENTITY,) * 12, 12)
            counts = tuple(12 * (state == s) for s in 'EUN')
            self.assertEqual(law(out), {counts: F(1)})
            self.assertEqual(out['state_period_covariance'], [['0'] * 3] * 3)

    def test_initial_age_mixture_includes_between_group_variance(self):
        exit_u = ((1, 0, 0), (1, 0, 0), (0, 0, 1))
        matrices = (IDENTITY, exit_u, IDENTITY)
        young = duration_occupancy_distribution('U', (1,), matrices, 2)
        old = duration_occupancy_distribution('U', (0, 1), matrices, 2)
        mixed = duration_occupancy_distribution('U', (F(1, 2), F(1, 2)), matrices, 2)
        self.assertEqual(young['state_period_covariance'][1][1], '0')
        self.assertEqual(old['state_period_covariance'][1][1], '0')
        self.assertEqual(mixed['state_period_covariance'][1][1], '1/4')
        self.assertEqual(law(mixed), {(0, 2, 0): F(1, 2), (1, 1, 0): F(1, 2)})
        self.assertEqual(mixed['state_period_covariance'][0][1], '-1/4')

    def test_mixture_linearity_of_law_not_covariance(self):
        matrices = (A, B, A, B, A, B)
        weights = (F(1, 4), F(1, 2), F(1, 4))
        for state in 'EUN':
            components = [law(duration_occupancy_distribution(state, (0,) * age + (1,), matrices, 4))
                          for age in range(3)]
            expected = {}
            for weight, component in zip(weights, components):
                for counts, probability in component.items():
                    expected[counts] = expected.get(counts, F(0)) + weight * probability
            self.assertEqual(law(duration_occupancy_distribution(state, weights, matrices, 4)), expected)

    def test_state_permutation_and_exact_json_round_trip(self):
        original = duration_occupancy_distribution('U', (F(1, 3), F(2, 3)), (A, B, A, B, A), 4)
        self.assertEqual(json.loads(json.dumps(original)), original)
        for permutation in permutations(range(3)):
            matrices = [tuple(tuple(m[i][j] for j in permutation) for i in permutation)
                        for m in (A, B, A, B, A)]
            out = duration_occupancy_distribution('EUN'[permutation.index(1)],
                                                  (F(1, 3), F(2, 3)), matrices, 4)
            expected = {tuple(counts[i] for i in permutation): p for counts, p in law(original).items()}
            self.assertEqual(law(out), expected)
            self.assert_moments_and_tails(out, expected)

    def test_inputs_are_detached_and_existing_mean_api_is_unchanged(self):
        weights = [F(1, 3), F(2, 3)]
        matrices = [[list(row) for row in m] for m in (A, B, A, B)]
        before = deepcopy((weights, matrices))
        expected = prevalent_duration_labor('U', weights, matrices, 3)
        out = duration_occupancy_distribution('U', weights, matrices, 3)
        self.assertEqual((weights, matrices), before)
        self.assertEqual(expected, prevalent_duration_labor('U', weights, matrices, 3))
        self.assertEqual(out['expected_state_periods'], expected['expected_state_periods'])

    def test_shared_input_guards(self):
        bad = [
            ('X', (1,), (A,), 1), ('U', (), (A,), 1), ('U', (1,) * 13, (A,), 1),
            ('U', (F(1, 2),), (A,), 1), ('U', (-1, 2), (A,) * 2, 1),
            ('U', (1.0,), (A,), 1), ('U', (True,), (A,), 1),
            ('U', (F(1, 2**129), 1 - F(1, 2**129)), (A,) * 2, 1),
            ('U', (1,), (), 1), ('U', (1,), (A,) * 24, 1),
            ('U', (0, 1), (A,), 1), ('U', (1,), (A,), True),
            ('U', (1,), (A,), 1.0), ('U', (1,), (A,) * 23, 13),
            ('U', (1,), (A,), -1), ('U', (1,), (((1, 0),) * 3,), 1),
            ('U', (1,), (((1, 0, 0),) * 2,), 1),
            ('U', (1,), (((True, 0, 0),) * 3,), 1),
            ('U', (1,), (((F(1, 2), 0, 0),) * 3,), 1),
            ('U', (1,), (((-1, 2, 0),) * 3,), 1),
        ]
        for args in bad:
            for api in (duration_occupancy_distribution, prevalent_duration_labor):
                with self.subTest(api=api.__name__, args=args), self.assertRaises(ValueError):
                    api(*args)

    def test_covariance_result_bit_guard_rejects_without_rounding(self):
        # Individually admissible exact inputs can have oversized pooled
        # second moments. Reject explicitly rather than approximate silently.
        matrices = []
        for age in range(1, 24):
            denominator = 2**127 - 2 * age - 1
            matrices.append(tuple((F(i, denominator), F(2 * i, denominator),
                                   F(denominator - 3 * i, denominator)) for i in range(1, 4)))
        with self.assertRaisesRegex(ValueError, 'state period covariance exceeds exact bit budget'):
            duration_occupancy_distribution('U', (F(1, 12),) * 12, matrices, 12)


if __name__ == '__main__':
    unittest.main()
