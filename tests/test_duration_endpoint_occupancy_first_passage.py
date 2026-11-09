from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations, product
import json
import unittest

from institutional_lab.duration_endpoint_occupancy_first_passage import (
    duration_endpoint_occupancy_first_passage as endpoint_passage,
)
from institutional_lab.duration_occupancy import (
    duration_endpoint_occupancy_distribution, duration_occupancy_distribution,
)
from institutional_lab.duration_occupancy_first_passage import duration_occupancy_first_passage
from institutional_lab.prevalent_duration_labor import prevalent_duration_labor


IDENTITY = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
A = ((F(1, 2), F(1, 3), F(1, 6)),
     (F(1, 4), F(1, 2), F(1, 4)),
     (F(1, 3), F(1, 3), F(1, 3)))
B = ((F(1, 4), F(1, 4), F(1, 2)),
     (F(1, 2), F(1, 4), F(1, 4)),
     (F(1, 2), 0, F(1, 2)))
SUMMARY_FIELDS = ('first_passage_history', 'hit_by_horizon_mass', 'right_censored_mass',
                  'restricted_expected_observed_periods', 'conditional_expected_hit_periods')


def joint_law(result):
    return {(row['first_hit_periods'], row['endpoint_state']): F(row['mass'])
            for row in result['joint_distribution']}


def enumerate_joint_paths(origin, weights, matrices, horizon, target, threshold):
    """Complete paths, with first hits calculated afterward from each prefix."""
    law = {}
    for initial_age, weight in enumerate(weights, 1):
        if not weight:
            continue
        for tail in product(range(3), repeat=horizon):
            path = (origin,) + tail
            probability, age = F(weight), initial_age
            for source, destination in zip(path, path[1:]):
                probability *= matrices[age - 1][source][destination]
                age = age + 1 if source == destination else 1
            hit = next((t for t in range(1, horizon + 1)
                        if path[:t].count(target) >= threshold), None)
            key = (hit, 'EUN'[path[-1]])
            if probability:
                law[key] = law.get(key, F(0)) + probability
    return law


class DurationEndpointOccupancyFirstPassageTests(unittest.TestCase):
    def assert_summary(self, row, hits, censored, *, conditional=False):
        def value(field):
            return row[('conditional_' if conditional and not field.startswith('conditional_')
                        else '') + field]
        history = value('first_passage_history')
        self.assertEqual(len(history), len(hits))
        for t, (record, hit) in enumerate(zip(history, hits), 1):
            risk = censored + sum(hits[t - 1:])
            cumulative = sum(hits[:t])
            self.assertEqual(record['observed_periods'], t)
            self.assertEqual(F(record['first_hit_mass']), hit)
            self.assertEqual(F(record['at_risk_mass']), risk)
            self.assertEqual(F(record['cumulative_hit_mass']), cumulative)
            self.assertEqual(F(record['not_yet_hit_mass']), 1 - cumulative)
            hazard = record['conditional_hit_hazard']
            self.assertEqual(F(hazard) if hazard is not None else None,
                             hit / risk if risk else None)
        hit_mass = sum(hits, F(0))
        moment = sum((t * hit for t, hit in enumerate(hits, 1)), F(0))
        self.assertEqual(F(value('hit_by_horizon_mass')), hit_mass)
        self.assertEqual(F(value('right_censored_mass')), censored)
        self.assertEqual(hit_mass + censored, 1)
        self.assertEqual(F(value('restricted_expected_observed_periods')),
                         moment + len(hits) * censored)
        mean = value('conditional_expected_hit_periods')
        self.assertEqual(F(mean) if mean is not None else None,
                         moment / hit_mass if hit_mass else None)

    def assert_joint(self, result, expected):
        self.assertEqual(joint_law(result), expected)
        self.assertEqual(len(result['joint_distribution']), len(expected))
        self.assertTrue(all(value > 0 for value in expected.values()))
        self.assertEqual(sum(expected.values()), 1)
        horizon = result['horizon']
        hits = [sum((value for (hit, _), value in expected.items() if hit == t), F(0))
                for t in range(1, horizon + 1)]
        censored = sum((value for (hit, _), value in expected.items() if hit is None), F(0))
        self.assert_summary(result, hits, censored)
        self.assertEqual([row['endpoint_state'] for row in result['by_endpoint']], list('EUN'))
        for state, row in zip('EUN', result['by_endpoint']):
            endpoint_mass = sum((value for (_, end), value in expected.items() if end == state), F(0))
            self.assertEqual(F(row['endpoint_mass']), endpoint_mass)
            self.assertEqual(F(result['endpoint_shares']['EUN'.index(state)]), endpoint_mass)
            if endpoint_mass:
                conditional_hits = [expected.get((t, state), F(0)) / endpoint_mass
                                    for t in range(1, horizon + 1)]
                conditional_censored = expected.get((None, state), F(0)) / endpoint_mass
                self.assert_summary(row, conditional_hits, conditional_censored, conditional=True)
            else:
                self.assertEqual(len(row), 7)
                self.assertTrue(all(value is None for key, value in row.items()
                                    if key.startswith('conditional_')))

    def assert_marginals(self, result, args, target, threshold):
        old = duration_occupancy_first_passage(*args, target_state=target, threshold=threshold)
        for key in SUMMARY_FIELDS:
            self.assertEqual(result[key], old[key])
        self.assertEqual(result['endpoint_shares'], prevalent_duration_labor(*args)['endpoint_shares'])

    def test_complete_path_oracle_all_states_ages_targets_and_short_horizons(self):
        matrices = (A, B, A, B, A, B, A)
        for origin in range(3):
            for weights in ((1,), (0, 1), (F(1, 4), F(1, 2), F(1, 4))):
                for horizon in range(5):
                    for target in range(3):
                        for threshold in range(1, 6):
                            with self.subTest(origin=origin, weights=weights, horizon=horizon,
                                              target=target, threshold=threshold):
                                args = ('EUN'[origin], weights, matrices, horizon)
                                result = endpoint_passage(*args, target_state='EUN'[target], threshold=threshold)
                                expected = enumerate_joint_paths(origin, weights, matrices,
                                                                 horizon, target, threshold)
                                self.assert_joint(result, expected)
                                self.assert_marginals(result, args, 'EUN'[target], threshold)

    def test_same_marginals_do_not_identify_endpoint_hit_law(self):
        stay = ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
        reverse = ((0, 1, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
        exit_u = ((1, 0, 0), (1, 0, 0), (0, 0, 1))
        a = endpoint_passage('U', (1,), (stay, IDENTITY), 2, target_state='E', threshold=1)
        b = endpoint_passage('U', (1,), (reverse, exit_u), 2, target_state='E', threshold=1)
        self.assert_joint(a, {(2, 'E'): F(1, 2), (None, 'U'): F(1, 2)})
        self.assert_joint(b, {(2, 'U'): F(1, 2), (None, 'E'): F(1, 2)})
        for key in (*SUMMARY_FIELDS, 'endpoint_shares'):
            self.assertEqual(a[key], b[key])
        self.assertEqual(a['by_endpoint'][0]['conditional_hit_by_horizon_mass'], '1')
        self.assertEqual(b['by_endpoint'][0]['conditional_hit_by_horizon_mass'], '0')

    def test_first_period_hit_continues_to_endpoint_but_endpoint_is_not_counted(self):
        cycle = ((0, 0, 1), (1, 0, 0), (0, 1, 0))
        for horizon in (1, 4):
            result = endpoint_passage('U', (1,), (cycle,) * horizon, horizon,
                                      target_state='U', threshold=1)
            self.assert_joint(result, {(1, 'E'): F(1)})
        unhit = endpoint_passage('U', (1,), (cycle,), 1, target_state='E', threshold=1)
        self.assert_joint(unhit, {(None, 'E'): F(1)})
        row = unhit['by_endpoint'][0]
        self.assertEqual(row['conditional_right_censored_mass'], '1')
        self.assertEqual(row['conditional_restricted_expected_observed_periods'], '1')
        self.assertIsNone(row['conditional_expected_hit_periods'])

    def test_returns_accumulate_and_never_overwrite_the_first_hit(self):
        swap = ((0, 1, 0), (1, 0, 0), (0, 0, 1))
        result = endpoint_passage('U', (1,), (swap,) * 6, 6, target_state='U', threshold=2)
        self.assert_joint(result, {(3, 'U'): F(1)})
        self.assertEqual([r['conditional_hit_hazard'] for r in
                          result['by_endpoint'][1]['conditional_first_passage_history']],
                         ['0', '0', '1', None, None, None])

    def test_zero_horizon_and_zero_probability_endpoints(self):
        for state in 'EUN':
            result = endpoint_passage(state, (0,) * 11 + (1,), (), 0,
                                      target_state=state, threshold=1)
            self.assert_joint(result, {(None, state): F(1)})
            self.assertEqual(result['by_endpoint']['EUN'.index(state)]['conditional_first_passage_history'], [])

    def test_final_transition_changes_joint_law_not_first_passage_marginal(self):
        exit_u = ((1, 0, 0), (1, 0, 0), (0, 0, 1))
        a = endpoint_passage('U', (1,), (IDENTITY,) * 3, 3, target_state='U', threshold=2)
        b = endpoint_passage('U', (1,), (IDENTITY, IDENTITY, exit_u), 3,
                             target_state='U', threshold=2)
        self.assert_joint(a, {(2, 'U'): F(1)})
        self.assert_joint(b, {(2, 'E'): F(1)})
        for key in SUMMARY_FIELDS:
            self.assertEqual(a[key], b[key])

    def test_conditional_histories_need_not_be_prefix_consistent(self):
        matrix = ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
        a = endpoint_passage('U', (1,), (matrix,) * 3, 2, target_state='E', threshold=1)
        b = endpoint_passage('U', (1,), (matrix,) * 3, 3, target_state='E', threshold=1)
        self.assertEqual(a['first_passage_history'], b['first_passage_history'][:2])
        self.assertEqual(a['by_endpoint'][0]['conditional_first_passage_history'][1]['first_hit_mass'], '2/3')
        self.assertEqual(b['by_endpoint'][0]['conditional_first_passage_history'][1]['first_hit_mass'], '4/7')

    def test_age_mixture_joint_linearity_and_endpoint_reweighting(self):
        first = ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
        exit_u = ((1, 0, 0), (1, 0, 0), (0, 0, 1))
        matrices, weights = (first, IDENTITY, exit_u), (F(1, 2), F(1, 2))
        result = endpoint_passage('U', weights, matrices, 2, target_state='E', threshold=1)
        components = [endpoint_passage('U', ages, matrices, 2, target_state='E', threshold=1)
                      for ages in ((1,), (0, 1))]
        expected = {}
        for weight, component in zip(weights, components):
            for key, mass in joint_law(component).items():
                expected[key] = expected.get(key, F(0)) + weight * mass
        self.assert_joint(result, expected)
        self.assertEqual(result['endpoint_shares'], ['3/4', '1/4', '0'])
        self.assertEqual(result['by_endpoint'][0]['conditional_hit_by_horizon_mass'], '1/3')
        naive = sum(w * F(c['by_endpoint'][0]['conditional_hit_by_horizon_mass'])
                    for w, c in zip(weights, components))
        self.assertEqual(naive, F(1, 2))

    def test_endpoint_occupancy_tail_crosscheck_and_weighted_recomposition(self):
        args = ('U', (F(1, 3), F(2, 3)), (A, B, A, B, A), 4)
        occupancy = duration_endpoint_occupancy_distribution(*args)
        for target in 'EUN':
            for threshold in range(1, 6):
                result = endpoint_passage(*args, target_state=target, threshold=threshold)
                restricted = F(0)
                hit_moment = F(0)
                for row, occupied in zip(result['by_endpoint'], occupancy['by_endpoint']):
                    mass = F(row['endpoint_mass'])
                    self.assertEqual(row['endpoint_mass'], occupied['endpoint_mass'])
                    if not mass:
                        continue
                    expected = (occupied['conditional_probability_at_least_state_periods']
                                ['EUN'.index(target)][threshold] if threshold <= 4 else '0')
                    self.assertEqual(row['conditional_hit_by_horizon_mass'], expected)
                    restricted += mass * F(row['conditional_restricted_expected_observed_periods'])
                    if row['conditional_expected_hit_periods'] is not None:
                        hit_moment += (mass * F(row['conditional_hit_by_horizon_mass'])
                                       * F(row['conditional_expected_hit_periods']))
                self.assertEqual(restricted, F(result['restricted_expected_observed_periods']))
                if F(result['hit_by_horizon_mass']):
                    self.assertEqual(hit_moment / F(result['hit_by_horizon_mass']),
                                     F(result['conditional_expected_hit_periods']))

    def test_maximum_age_horizon_and_threshold_bounds(self):
        args = ('U', (F(1, 12),) * 12, (A, B) * 11 + (A,), 12)
        for target in 'EUN':
            for threshold in (1, 6, 12):
                result = endpoint_passage(*args, target_state=target, threshold=threshold)
                self.assert_joint(result, joint_law(result))
                self.assert_marginals(result, args, target, threshold)
        absorbing = endpoint_passage('U', (1,) + (0,) * 11, (IDENTITY,) * 12, 12,
                                    target_state='U', threshold=12)
        self.assert_joint(absorbing, {(12, 'U'): F(1)})

    def test_rare_positive_endpoint_and_hit_are_not_treated_as_null(self):
        rare = F(1, 2**127)
        matrix = ((1, 0, 0), (rare, 1 - rare, 0), (0, 0, 1))
        result = endpoint_passage('U', (1,), (matrix,) * 2, 2, target_state='E', threshold=1)
        self.assert_joint(result, {(2, 'E'): rare, (None, 'E'): rare * (1 - rare),
                                   (None, 'U'): (1 - rare)**2})
        self.assertEqual(F(result['by_endpoint'][0]['conditional_hit_by_horizon_mass']), 1 / (2 - rare))

    def test_relabeling_json_and_input_immutability_preserve_existing_outputs(self):
        weights = [F(1, 3), F(2, 3)]
        matrices = [[list(row) for row in m] for m in (A, B, A, B, A)]
        args = ('U', weights, matrices, 4)
        before = deepcopy((weights, matrices))
        old = [api(*args) for api in (prevalent_duration_labor,
                                     duration_occupancy_distribution, duration_endpoint_occupancy_distribution)]
        old_passage = duration_occupancy_first_passage(*args, target_state='E', threshold=2)
        result = endpoint_passage(*args, target_state='E', threshold=2)
        self.assertEqual(json.loads(json.dumps(result)), result)
        self.assertEqual((weights, matrices), before)
        self.assertEqual([api(*args) for api in (prevalent_duration_labor,
                                               duration_occupancy_distribution, duration_endpoint_occupancy_distribution)], old)
        self.assertEqual(duration_occupancy_first_passage(*args, target_state='E', threshold=2), old_passage)
        for permutation in permutations(range(3)):
            renamed = [tuple(tuple(m[i][j] for j in permutation) for i in permutation) for m in matrices]
            out = endpoint_passage('EUN'[permutation.index(1)], weights, renamed, 4,
                                   target_state='EUN'[permutation.index(0)], threshold=2)
            expected = {(hit, 'EUN'[permutation.index('EUN'.index(state))]): mass
                        for (hit, state), mass in joint_law(result).items()}
            self.assert_joint(out, expected)
        weights[0] = 0
        matrices[0][0][0] = 0
        self.assertEqual(result['initial_age_weights'], ['1/3', '2/3'])

    def test_invalid_targets_thresholds_and_shared_inputs(self):
        for target in ('X', 'EU', '', 0, None, True):
            with self.subTest(target=target), self.assertRaises(ValueError):
                endpoint_passage('U', (1,), (A,), 1, target_state=target, threshold=1)
        for threshold in (0, -1, 13, True, 1.0, F(1), '1', None):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                endpoint_passage('U', (1,), (A,), 1, target_state='U', threshold=threshold)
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
            for threshold in (1, 12):
                with self.subTest(args=args, threshold=threshold), self.assertRaises(ValueError):
                    endpoint_passage(*args, target_state='U', threshold=threshold)


if __name__ == '__main__':
    unittest.main()
