from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations, product
import json
import unittest

from institutional_lab.duration_joint_occupancy_first_passage import (
    duration_joint_occupancy_first_passage as joint_passage,
)
from institutional_lab.duration_occupancy_first_passage import duration_occupancy_first_passage
from institutional_lab.duration_endpoint_occupancy_first_passage import duration_endpoint_occupancy_first_passage
from institutional_lab.duration_occupancy import duration_occupancy_distribution


I = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
A = ((F(1, 2), F(1, 3), F(1, 6)),
     (F(1, 4), F(1, 2), F(1, 4)),
     (F(1, 3), F(1, 3), F(1, 3)))
B = ((F(1, 4), F(1, 4), F(1, 2)),
     (F(1, 2), F(1, 4), F(1, 4)),
     (F(1, 2), 0, F(1, 2)))
FIELDS = ('first_passage_history', 'hit_by_horizon_mass', 'right_censored_mass',
          'restricted_expected_observed_periods', 'conditional_expected_hit_periods')


def law(result):
    return {tuple(row['first_hit_periods']): F(row['mass']) for row in result['joint_distribution']}


def enumerate_paths(origin, weights, matrices, horizon, targets, thresholds):
    """Independent complete-path enumeration: calculate both hits afterward.

    Include endpoint X_h to check its exclusion from counts, and sum all h
    transition products independently of the production capped-state recurrence.
    """
    result = {}
    for initial_age, weight in enumerate(weights, 1):
        for tail in product(range(3), repeat=horizon):
            if not weight:
                continue
            path = (origin,) + tail
            probability, age = F(weight), initial_age
            for source, destination in zip(path, path[1:]):
                probability *= matrices[age - 1][source][destination]
                age = age + 1 if source == destination else 1
            hits = tuple(next((t for t in range(1, horizon + 1)
                               if path[:t].count(target) >= threshold), None)
                         for target, threshold in zip(targets, thresholds))
            if probability:
                result[hits] = result.get(hits, F(0)) + probability
    return result


class DurationJointOccupancyFirstPassageTests(unittest.TestCase):
    def assert_law(self, result, expected):
        self.assertEqual(law(result), expected)
        self.assertEqual(len(result['joint_distribution']), len(expected))
        self.assertEqual(sum(expected.values()), 1)
        self.assertTrue(all(value > 0 for value in expected.values()))
        self.assertFalse(any(a is not None and a == b for a, b in expected))
        horizon = result['horizon']
        actual_order = [tuple(row['first_hit_periods']) for row in result['joint_distribution']]
        self.assertEqual(actual_order, sorted(actual_order, key=lambda pair:
                         tuple(h if h is not None else horizon + 1 for h in pair)))
        status = {tuple(row['hit_by_horizon']): F(row['mass'])
                  for row in result['hit_status_distribution']}
        self.assertEqual(len(result['hit_status_distribution']), 4)
        for flags in product((False, True), repeat=2):
            self.assertEqual(status[flags], sum((value for hits, value in expected.items()
                             if tuple(hit is not None for hit in hits) == flags), F(0)))
        both = status[True, True]
        self.assertEqual(F(result['both_hit_by_horizon_mass']), both)
        for i, marginal in enumerate(result['marginals']):
            self.assertEqual(marginal['target_state'], result['target_states'][i])
            self.assertEqual(marginal['threshold'], result['thresholds'][i])
            hits = [sum((value for pair, value in expected.items() if pair[i] == t), F(0))
                    for t in range(1, horizon + 1)]
            censored = sum((value for pair, value in expected.items() if pair[i] is None), F(0))
            moment = sum((t * hit for t, hit in enumerate(hits, 1)), F(0))
            self.assertEqual(F(marginal['hit_by_horizon_mass']), 1 - censored)
            self.assertEqual(F(marginal['right_censored_mass']), censored)
            self.assertEqual(F(marginal['restricted_expected_observed_periods']), moment + horizon * censored)
            mean = marginal['conditional_expected_hit_periods']
            self.assertEqual(F(mean) if mean is not None else None,
                             moment / (1 - censored) if censored != 1 else None)
            other = sum((v for pair, v in expected.items() if pair[1 - i] is not None), F(0))
            conditional = marginal['conditional_hit_by_horizon_given_other_hit']
            self.assertEqual(F(conditional) if conditional is not None else None,
                             both / other if other else None)
            self.assertEqual(len(marginal['first_passage_history']), horizon)
            for t, row in enumerate(marginal['first_passage_history'], 1):
                risk = censored + sum(hits[t - 1:])
                self.assertEqual(row['observed_periods'], t)
                self.assertEqual(F(row['at_risk_mass']), risk)
                self.assertEqual(F(row['first_hit_mass']), hits[t - 1])
                self.assertEqual(F(row['cumulative_hit_mass']), sum(hits[:t]))
                self.assertEqual(F(row['not_yet_hit_mass']), 1 - sum(hits[:t]))
                hazard = row['conditional_hit_hazard']
                self.assertEqual(F(hazard) if hazard is not None else None,
                                 hits[t - 1] / risk if risk else None)
        p, q = [F(row['hit_by_horizon_mass']) for row in result['marginals']]
        self.assertEqual([F(v) for v in result['both_hit_frechet_bounds']],
                         [max(0, p + q - 1), min(p, q)])
        self.assertEqual(F(result['hit_indicator_covariance']), both - p * q)

    def assert_marginals(self, result, args):
        for state, threshold, marginal in zip(result['target_states'], result['thresholds'], result['marginals']):
            single = duration_occupancy_first_passage(*args, target_state=state, threshold=threshold)
            self.assertEqual({key: marginal[key] for key in FIELDS},
                             {key: single[key] for key in FIELDS})

    def test_complete_paths_all_states_target_orders_ages_and_short_horizons(self):
        matrices = (A, B, A, B, A, B, A)
        for origin in range(3):
            for weights in ((1,), (0, 1), (F(1, 4), F(1, 2), F(1, 4))):
                for horizon in range(5):
                    for targets in permutations(range(3), 2):
                        for thresholds in ((1, 1), (1, 2), (2, 1), (2, 2), (3, 2), (4, 5)):
                            with self.subTest(origin=origin, weights=weights, horizon=horizon,
                                              targets=targets, thresholds=thresholds):
                                args = ('EUN'[origin], weights, matrices, horizon)
                                result = joint_passage(*args, target_states=tuple('EUN'[t] for t in targets),
                                                       thresholds=thresholds)
                                self.assert_law(result, enumerate_paths(origin, weights, matrices,
                                                                       horizon, targets, thresholds))
                                self.assert_marginals(result, args)

    def test_same_marginal_and_endpoint_laws_different_joint_hit_association(self):
        a1 = ((0, 1, 0), (1, 0, 0), (1, 0, 0))
        b1 = ((1, 0, 0), (1, 0, 0), (1, 0, 0))
        ne = ((1, 0, 0), (0, 1, 0), (1, 0, 0))
        nu = ((1, 0, 0), (0, 1, 0), (0, 1, 0))
        inputs = [('N', (F(1, 2), F(1, 2)), matrices, 3)
                  for matrices in ((a1, I, I, ne), (b1, I, nu, ne))]
        a, b = [joint_passage(*args, target_states=('E', 'U'), thresholds=(1, 1)) for args in inputs]
        self.assert_law(a, {(2, 3): F(1, 2), (None, None): F(1, 2)})
        self.assert_law(b, {(2, None): F(1, 2), (None, 3): F(1, 2)})
        for i, state in enumerate(('E', 'U')):
            for field in FIELDS:
                self.assertEqual(a['marginals'][i][field], b['marginals'][i][field])
            endpoint = [duration_endpoint_occupancy_first_passage(*args, target_state=state, threshold=1)
                        for args in inputs]
            self.assertEqual(endpoint[0], endpoint[1])
        self.assertEqual(a['both_hit_by_horizon_mass'], '1/2')
        self.assertEqual(b['both_hit_by_horizon_mass'], '0')
        self.assertEqual(a['hit_indicator_covariance'], '1/4')
        self.assertEqual(b['hit_indicator_covariance'], '-1/4')
        self.assertEqual(a['marginals'][0]['conditional_hit_by_horizon_given_other_hit'], '1')
        self.assertEqual(b['marginals'][0]['conditional_hit_by_horizon_given_other_hit'], '0')

    def test_return_counts_and_immutable_hits_after_both_thresholds(self):
        swap = ((0, 1, 0), (1, 0, 0), (0, 0, 1))
        for horizon in (4, 6, 12):
            out = joint_passage('U', (1,), (swap,) * horizon, horizon,
                                target_states=('U', 'E'), thresholds=(2, 2))
            self.assert_law(out, {(3, 4): F(1)})
        out = joint_passage('U', (1,), (swap,) * 2, 2,
                            target_states=('U', 'E'), thresholds=(1, 2))
        self.assert_law(out, {(1, None): F(1)})

    def test_zero_indicator_covariance_does_not_imply_independent_times(self):
        matrix = ((0, 1, 0), (1, 0, 0), (F(1, 2), F(1, 2), 0))
        out = joint_passage('N', (1,), (matrix,) * 5, 5,
                            target_states=('E', 'U'), thresholds=(2, 2))
        self.assert_law(out, {(4, 5): F(1, 2), (5, 4): F(1, 2)})
        self.assertEqual(out['hit_indicator_covariance'], '0')
        self.assertEqual(out['both_hit_by_horizon_mass'], '1')

    def test_joint_hit_status_matches_occupation_count_tails(self):
        args = ('U', (F(1, 3), F(2, 3)), (A, B, A, B, A), 4)
        occupancy = duration_occupancy_distribution(*args)['occupancy_distribution']
        for targets in permutations(range(3), 2):
            for thresholds in ((1, 1), (2, 2), (2, 3), (5, 1)):
                out = joint_passage(*args, target_states=tuple('EUN'[t] for t in targets),
                                    thresholds=thresholds)
                for row in out['hit_status_distribution']:
                    expected = sum((F(item['mass']) for item in occupancy
                                    if [item['state_periods'][target] >= threshold
                                        for target, threshold in zip(targets, thresholds)]
                                    == row['hit_by_horizon']), F(0))
                    self.assertEqual(F(row['mass']), expected)

    def test_zero_horizon_large_initial_age_and_all_censored(self):
        for origin in 'EUN':
            out = joint_passage(origin, (0,) * 11 + (1,), (), 0,
                                target_states=('E', 'U'), thresholds=(1, 12))
            self.assert_law(out, {(None, None): F(1)})
        out = joint_passage('E', (0,) * 11 + (1,), (I,) * 14, 3,
                            target_states=('E', 'U'), thresholds=(4, 1))
        self.assert_law(out, {(None, None): F(1)})

    def test_final_transition_does_not_count_and_prefix_marginals_are_consistent(self):
        swap = ((0, 1, 0), (1, 0, 0), (0, 0, 1))
        a = joint_passage('U', (1,), (I, I, I), 3,
                          target_states=('U', 'E'), thresholds=(3, 1))
        b = joint_passage('U', (1,), (I, I, swap), 3,
                          target_states=('U', 'E'), thresholds=(3, 1))
        self.assertEqual(a, b)
        self.assert_law(a, {(3, None): F(1)})
        args = ('N', (F(1, 3), F(2, 3)), (A, B) * 3)
        short = joint_passage(*args, 3, target_states=('E', 'U'), thresholds=(1, 2))
        long = joint_passage(*args, 5, target_states=('E', 'U'), thresholds=(1, 2))
        for short_row, long_row in zip(short['marginals'], long['marginals']):
            self.assertEqual(short_row['first_passage_history'], long_row['first_passage_history'][:3])
        collapsed = {}
        for pair, value in law(long).items():
            key = tuple(t if t is not None and t <= 3 else None for t in pair)
            collapsed[key] = collapsed.get(key, F(0)) + value
        self.assertEqual(collapsed, law(short))

    def test_initial_age_mixture_linearity_and_rare_conditional_probabilities(self):
        args = ('N', (F(1, 3), F(2, 3)), (A, B, A, B, A), 4)
        out = joint_passage(*args, target_states=('E', 'U'), thresholds=(1, 2))
        expected = {}
        for weight, ages in zip(args[1], ((1,), (0, 1))):
            component = joint_passage(args[0], ages, args[2], args[3],
                                      target_states=('E', 'U'), thresholds=(1, 2))
            for pair, mass in law(component).items():
                expected[pair] = expected.get(pair, F(0)) + weight * mass
        self.assert_law(out, expected)
        rare = F(1, 2**127)
        matrix = ((1, 0, 0), (rare, 1 - rare, 0), (0, 0, 1))
        out = joint_passage('U', (1,), (matrix,) * 2, 2,
                            target_states=('U', 'E'), thresholds=(1, 1))
        self.assert_law(out, {(1, 2): rare, (1, None): 1 - rare})
        self.assertEqual(out['marginals'][0]['conditional_hit_by_horizon_given_other_hit'], '1')
        self.assertEqual(F(out['marginals'][1]['conditional_hit_by_horizon_given_other_hit']), rare)

    def test_maximum_age_horizon_threshold_and_impossible_both_hit(self):
        args = ('U', (F(1, 12),) * 12, (A, B) * 11 + (A,), 12)
        for thresholds in ((1, 1), (3, 4), (6, 6), (12, 12)):
            out = joint_passage(*args, target_states=('E', 'U'), thresholds=thresholds)
            self.assert_law(out, law(out))
            self.assert_marginals(out, args)
        self.assertEqual(out['both_hit_by_horizon_mass'], '0')
        absorbing = joint_passage('U', (1,), (I,) * 12, 12,
                                  target_states=('U', 'E'), thresholds=(12, 12))
        self.assert_law(absorbing, {(12, None): F(1)})

    def test_target_swap_state_relabelling_json_and_unchanged_inputs_outputs(self):
        weights, matrices = [F(1, 3), F(2, 3)], [[list(row) for row in m] for m in (A, B, A, B, A)]
        args = ('U', weights, matrices, 4)
        before = deepcopy((weights, matrices))
        existing = duration_occupancy_distribution(*args)
        out = joint_passage(*args, target_states=['E', 'N'], thresholds=[1, 2])
        self.assertEqual(json.loads(json.dumps(out)), out)
        self.assertEqual((weights, matrices), before)
        self.assertEqual(duration_occupancy_distribution(*args), existing)
        swapped = joint_passage(*args, target_states=('N', 'E'), thresholds=(2, 1))
        self.assert_law(swapped, {(b, a): mass for (a, b), mass in law(out).items()})
        self.assertEqual(swapped['marginals'], list(reversed(out['marginals'])))
        for perm in permutations(range(3)):
            renamed = [tuple(tuple(m[i][j] for j in perm) for i in perm) for m in matrices]
            changed = joint_passage('EUN'[perm.index(1)], weights, renamed, 4,
                                    target_states=('EUN'[perm.index(0)], 'EUN'[perm.index(2)]), thresholds=(1, 2))
            self.assert_law(changed, law(out))
        weights[0] = 0
        matrices[0][0][0] = 0
        self.assertEqual(out['initial_age_weights'], ['1/3', '2/3'])

    def test_invalid_targets_thresholds_and_shared_inputs(self):
        for targets in (None, 'EU', {'E', 'U'}, (), ('E',), ('E', 'U', 'N'), ('U', 'U'), ('e', 'U'), ('X', 'U'), (0, 'U'), (True, 'U')):
            with self.subTest(targets=targets), self.assertRaises(ValueError):
                joint_passage('U', (1,), (A,), 1, target_states=targets, thresholds=(1, 1))
        for thresholds in (None, '12', (), (1,), (1, 2, 3), (True, 1), (1, 1.0), (F(1), 1), (0, 1), (1, -1), (1, 13)):
            with self.subTest(thresholds=thresholds), self.assertRaises(ValueError):
                joint_passage('U', (1,), (A,), 1, target_states=('E', 'U'), thresholds=thresholds)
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
            with self.subTest(args=args), self.assertRaises(ValueError):
                joint_passage(*args, target_states=('E', 'U'), thresholds=(1, 12))
        # Even unused supplied matrices are validated at horizon zero.
        with self.assertRaises(ValueError):
            joint_passage('U', (1,), (A, ((True, 0, 0),) * 3), 0,
                          target_states=('E', 'U'), thresholds=(1, 1))

    def test_real_result_bit_guard_is_active_under_optimized_python(self):
        # Every input entry fits 128 bits, but exact covariance exceeds 12,000.
        # No monkeypatch or reduced budget: reject rather than round the result.
        matrices = []
        for age in range(23):
            rows = []
            for state in range(3):
                denominator = 2**127 + 2 * (3 * age + state) + 1
                values = (F(1, denominator), F(2, denominator), F(denominator - 3, denominator))
                rows.append(tuple(values[(destination + state) % 3] for destination in range(3)))
            matrices.append(tuple(rows))
        with self.assertRaisesRegex(ValueError, 'threshold hit indicator covariance exceeds exact bit budget'):
            joint_passage('U', (F(1, 12),) * 12, matrices, 12,
                          target_states=('E', 'N'), thresholds=(1, 1))


if __name__ == '__main__':
    unittest.main()
