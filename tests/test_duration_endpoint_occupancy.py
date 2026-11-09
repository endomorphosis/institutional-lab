from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations, product
import json
import unittest

from institutional_lab.duration_occupancy import (
    duration_endpoint_occupancy_distribution, duration_occupancy_distribution,
)
from institutional_lab.prevalent_duration_labor import prevalent_duration_labor


IDENTITY = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
A = ((F(1, 2), F(1, 3), F(1, 6)),
     (F(1, 4), F(1, 2), F(1, 4)),
     (F(1, 3), F(1, 3), F(1, 3)))
B = ((F(1, 4), F(1, 4), F(1, 2)),
     (F(1, 2), F(1, 4), F(1, 4)),
     (F(1, 2), 0, F(1, 2)))


def joint_law(result):
    return {(tuple(row['state_periods']), row['endpoint_state']): F(row['mass'])
            for row in result['joint_distribution']}


def count_law(records):
    return {tuple(row['state_periods']): F(row['mass']) for row in records}


def enumerate_complete_paths(origin, weights, matrices, horizon):
    """Independent path oracle: no propagated occupation or endpoint buckets."""
    result = {}
    for initial_age, weight in enumerate(weights, 1):
        for tail in product(range(3), repeat=horizon):
            path = (origin,) + tail
            age, probability = initial_age, F(weight)
            for source, destination in zip(path, path[1:]):
                probability *= matrices[age - 1][source][destination]
                age = age + 1 if source == destination else 1
            counts = tuple(path[:-1].count(state) for state in range(3))
            key = (counts, 'EUN'[path[-1]])
            result[key] = result.get(key, F(0)) + probability
    return {key: value for key, value in result.items() if value}


class DurationEndpointOccupancyTests(unittest.TestCase):
    def assert_conditionals(self, result, expected):
        self.assertEqual([row['endpoint_state'] for row in result['by_endpoint']], list('EUN'))
        for state, row in zip('EUN', result['by_endpoint']):
            self.assertEqual(set(row), {
                'endpoint_state', 'endpoint_mass', 'conditional_occupancy_distribution',
                'conditional_expected_state_periods', 'conditional_state_period_covariance',
                'conditional_probability_at_least_state_periods'})
            subset = {counts: value for (counts, endpoint), value in expected.items()
                      if endpoint == state}
            mass = sum(subset.values(), F(0))
            self.assertEqual(F(row['endpoint_mass']), mass)
            self.assertEqual(F(result['endpoint_shares']['EUN'.index(state)]), mass)
            if not mass:
                self.assertTrue(all(value is None for key, value in row.items()
                                    if key.startswith('conditional_')))
                continue
            law = {counts: value / mass for counts, value in subset.items()}
            self.assertEqual(count_law(row['conditional_occupancy_distribution']), law)
            means = [sum(counts[i] * value for counts, value in law.items()) for i in range(3)]
            covariance = [[sum((counts[i] - means[i]) * (counts[j] - means[j]) * value
                               for counts, value in law.items())
                           for j in range(3)] for i in range(3)]
            tails = [[sum(value for counts, value in law.items() if counts[i] >= k)
                      for k in range(result['horizon'] + 1)] for i in range(3)]
            self.assertEqual(list(map(F, row['conditional_expected_state_periods'])), means)
            self.assertEqual([list(map(F, x)) for x in row['conditional_state_period_covariance']], covariance)
            self.assertEqual([list(map(F, x)) for x in row['conditional_probability_at_least_state_periods']], tails)
            self.assertEqual(sum(means), result['horizon'])
            self.assertTrue(all(sum(r) == 0 for r in covariance))
            self.assertTrue(all(covariance[i][i] >= 0 for i in range(3)))

    def assert_recovers_unconditional(self, result, unconditional):
        recovered = {}
        for (counts, _), value in joint_law(result).items():
            recovered[counts] = recovered.get(counts, F(0)) + value
        self.assertEqual(recovered, count_law(unconditional['occupancy_distribution']))
        self.assertEqual(result['endpoint_shares'], unconditional['endpoint_shares'])
        means = list(map(F, unconditional['expected_state_periods']))
        recovered_mean = [F(0)] * 3
        recovered_covariance = [[F(0)] * 3 for _ in range(3)]
        recovered_tails = [[F(0)] * (result['horizon'] + 1) for _ in range(3)]
        for row in result['by_endpoint']:
            mass = F(row['endpoint_mass'])
            if not mass:
                continue
            conditional_mean = list(map(F, row['conditional_expected_state_periods']))
            for i in range(3):
                recovered_mean[i] += mass * conditional_mean[i]
                for j in range(3):
                    # Law of total covariance, including variation between means.
                    recovered_covariance[i][j] += mass * (
                        F(row['conditional_state_period_covariance'][i][j])
                        + (conditional_mean[i] - means[i]) * (conditional_mean[j] - means[j]))
                for k in range(result['horizon'] + 1):
                    recovered_tails[i][k] += mass * F(row['conditional_probability_at_least_state_periods'][i][k])
        self.assertEqual(recovered_mean, means)
        self.assertEqual(recovered_covariance, [list(map(F, row)) for row in unconditional['state_period_covariance']])
        self.assertEqual(recovered_tails, [list(map(F, row)) for row in unconditional['probability_at_least_state_periods']])

    def test_complete_paths_all_origins_initial_age_mixtures_and_short_horizons(self):
        matrices = (A, B, A, B, A, B, A)
        for origin in range(3):
            for weights in ((1,), (F(1, 4), F(1, 2), F(1, 4)), (0, 1)):
                for horizon in range(5):
                    with self.subTest(origin=origin, weights=weights, horizon=horizon):
                        result = duration_endpoint_occupancy_distribution('EUN'[origin], weights, matrices, horizon)
                        expected = enumerate_complete_paths(origin, weights, matrices, horizon)
                        self.assertEqual(joint_law(result), expected)
                        self.assert_conditionals(result, expected)
                        base = duration_occupancy_distribution('EUN'[origin], weights, matrices, horizon)
                        self.assert_recovers_unconditional(result, base)

    def test_identical_marginals_hide_opposite_endpoint_exposures(self):
        stay = ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
        reverse = ((0, 1, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
        exit_u = ((1, 0, 0), (1, 0, 0), (0, 0, 1))
        args_a = ('U', (1,), (stay, IDENTITY), 2)
        args_b = ('U', (1,), (reverse, exit_u), 2)
        # All old-API outputs are identical, including every count probability.
        self.assertEqual(duration_occupancy_distribution(*args_a), duration_occupancy_distribution(*args_b))
        a = duration_endpoint_occupancy_distribution(*args_a)
        b = duration_endpoint_occupancy_distribution(*args_b)
        self.assertEqual(a['endpoint_shares'], ['1/2', '1/2', '0'])
        self.assertEqual(a['by_endpoint'][0]['conditional_expected_state_periods'], ['1', '1', '0'])
        self.assertEqual(b['by_endpoint'][0]['conditional_expected_state_periods'], ['0', '2', '0'])
        self.assertEqual(a['by_endpoint'][1]['conditional_expected_state_periods'], ['0', '2', '0'])
        self.assertEqual(b['by_endpoint'][1]['conditional_expected_state_periods'], ['1', '1', '0'])
        self.assertNotEqual(joint_law(a), joint_law(b))

    def test_zero_horizon_and_impossible_endpoints(self):
        for state in 'EUN':
            result = duration_endpoint_occupancy_distribution(state, (0,) * 11 + (1,), (), 0)
            expected = {((0, 0, 0), state): F(1)}
            self.assertEqual(joint_law(result), expected)
            self.assert_conditionals(result, expected)

    def test_last_transition_changes_conditioning_not_counted_periods(self):
        cycle = ((0, 0, 1), (1, 0, 0), (0, 1, 0))
        one = duration_endpoint_occupancy_distribution('U', (1,), (cycle,), 1)
        self.assertEqual(joint_law(one), {((0, 1, 0), 'E'): F(1)})
        four = duration_endpoint_occupancy_distribution('U', (1,), (cycle,) * 4, 4)
        self.assertEqual(joint_law(four), {((1, 2, 1), 'E'): F(1)})

    def test_horizon_one_counts_fixed_despite_endpoint_uncertainty(self):
        result = duration_endpoint_occupancy_distribution('U', (1,), (A,), 1)
        self.assertEqual(result['endpoint_shares'], ['1/4', '1/2', '1/4'])
        for row in result['by_endpoint']:
            self.assertEqual(count_law(row['conditional_occupancy_distribution']), {(0, 1, 0): F(1)})
            self.assertEqual(row['conditional_state_period_covariance'], [['0'] * 3] * 3)

    def test_maximum_horizon_and_age_mixture_recompose_existing_model(self):
        weights = (F(1, 12),) * 12
        matrices = (A, B) * 11 + (A,)
        for state in 'EUN':
            result = duration_endpoint_occupancy_distribution(state, weights, matrices, 12)
            base = duration_occupancy_distribution(state, weights, matrices, 12)
            self.assertEqual(result['endpoint_shares'], prevalent_duration_labor(state, weights, matrices, 12)['endpoint_shares'])
            self.assert_conditionals(result, joint_law(result))
            self.assert_recovers_unconditional(result, base)

    def test_absorbing_state_and_trailing_zero_age_weights(self):
        for state in 'EUN':
            result = duration_endpoint_occupancy_distribution(state, (1,) + (0,) * 11, (IDENTITY,) * 12, 12)
            expected = {(tuple(12 * (s == state) for s in 'EUN'), state): F(1)}
            self.assertEqual(joint_law(result), expected)
            self.assert_conditionals(result, expected)

    def test_endpoint_conditioning_updates_initial_age_mixture(self):
        first = ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
        exit_u = ((1, 0, 0), (1, 0, 0), (0, 0, 1))
        result = duration_endpoint_occupancy_distribution('U', (F(1, 2), F(1, 2)),
                                                          (first, IDENTITY, exit_u), 2)
        # Young spells reach E with probability 1/2, older spells with probability 1.
        # Equal initial weights become 1/3 young and 2/3 old among E endpoints.
        self.assertEqual(result['endpoint_shares'], ['3/4', '1/4', '0'])
        self.assertEqual(result['by_endpoint'][0]['conditional_state_period_covariance'][1][1], '2/9')
        self.assertEqual(count_law(result['by_endpoint'][0]['conditional_occupancy_distribution']),
                         {(0, 2, 0): F(2, 3), (1, 1, 0): F(1, 3)})
        self.assertEqual(count_law(result['by_endpoint'][1]['conditional_occupancy_distribution']),
                         {(0, 2, 0): F(1)})

    def test_rare_positive_endpoint_is_not_treated_as_impossible(self):
        rare = F(1, 2**127)
        matrix = ((1, 0, 0), (rare, 1 - rare, 0), (0, 0, 1))
        result = duration_endpoint_occupancy_distribution('U', (1,), (matrix,), 1)
        self.assertEqual(F(result['by_endpoint'][0]['endpoint_mass']), rare)
        self.assertEqual(count_law(result['by_endpoint'][0]['conditional_occupancy_distribution']),
                         {(0, 1, 0): F(1)})
        self.assertIsNone(result['by_endpoint'][2]['conditional_occupancy_distribution'])

    def test_state_permutations_and_json_round_trip(self):
        original = duration_endpoint_occupancy_distribution('U', (F(1, 3), F(2, 3)), (A, B, A, B, A), 4)
        self.assertEqual(json.loads(json.dumps(original)), original)
        for permutation in permutations(range(3)):
            matrices = [tuple(tuple(matrix[i][j] for j in permutation) for i in permutation)
                        for matrix in (A, B, A, B, A)]
            result = duration_endpoint_occupancy_distribution('EUN'[permutation.index(1)],
                                                              (F(1, 3), F(2, 3)), matrices, 4)
            expected = {(tuple(counts[i] for i in permutation), 'EUN'[permutation.index('EUN'.index(state))]): value
                        for (counts, state), value in joint_law(original).items()}
            self.assertEqual(joint_law(result), expected)
            self.assert_conditionals(result, expected)

    def test_inputs_are_not_mutated_and_existing_output_is_unchanged(self):
        weights = [F(1, 3), F(2, 3)]
        matrices = [[list(row) for row in matrix] for matrix in (A, B, A, B)]
        before = deepcopy((weights, matrices))
        base = duration_occupancy_distribution('U', weights, matrices, 3)
        duration_endpoint_occupancy_distribution('U', weights, matrices, 3)
        self.assertEqual((weights, matrices), before)
        self.assertEqual(duration_occupancy_distribution('U', weights, matrices, 3), base)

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
            ('U', (1,), (((True, 0, 0),) * 3,), 1),
            ('U', (1,), (((F(1, 2), 0, 0),) * 3,), 1),
        ]
        for args in bad:
            with self.subTest(args=args), self.assertRaises(ValueError):
                duration_endpoint_occupancy_distribution(*args)

    def test_conditional_covariance_bit_guard_rejects_without_rounding(self):
        matrices = []
        for age in range(1, 24):
            denominator = 2**127 - 2 * age - 1
            matrices.append(tuple((F(i, denominator), F(2 * i, denominator),
                                   F(denominator - 3 * i, denominator)) for i in range(1, 4)))
        with self.assertRaisesRegex(ValueError, 'state period covariance exceeds exact bit budget'):
            duration_endpoint_occupancy_distribution('U', (F(1, 12),) * 12, matrices, 12)


if __name__ == '__main__':
    unittest.main()
