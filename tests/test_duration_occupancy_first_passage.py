from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations, product
import json
import unittest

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


def enumerate_first_hits(origin, weights, matrices, horizon, target, threshold):
    """Independent complete paths, with the excluded endpoint still present."""
    hits = [F(0)] * horizon
    censored = F(0)
    for initial_age, weight in enumerate(weights, 1):
        for tail in product(range(3), repeat=horizon):
            path = (origin,) + tail
            probability, age = F(weight), initial_age
            for source, destination in zip(path, path[1:]):
                probability *= matrices[age - 1][source][destination]
                age = age + 1 if source == destination else 1
            counted = 0
            for index, state in enumerate(path[:-1]):
                counted += state == target
                if counted == threshold:
                    hits[index] += probability
                    break
            else:
                censored += probability
    return hits, censored


class DurationOccupancyFirstPassageTests(unittest.TestCase):
    def assert_law(self, out, hits, censored):
        cumulative = F(0)
        risk = F(1)
        restricted = F(0)
        self.assertEqual(len(out['first_passage_history']), len(hits))
        for t, (row, hit) in enumerate(zip(out['first_passage_history'], hits), 1):
            restricted += risk
            cumulative += hit
            self.assertEqual(row['observed_periods'], t)
            self.assertEqual(F(row['at_risk_mass']), risk)
            self.assertEqual(F(row['first_hit_mass']), hit)
            self.assertEqual(F(row['cumulative_hit_mass']), cumulative)
            self.assertEqual(F(row['not_yet_hit_mass']), 1 - cumulative)
            self.assertEqual(None if row['conditional_hit_hazard'] is None
                             else F(row['conditional_hit_hazard']), hit / risk if risk else None)
            risk -= hit
        first_moment = sum((t * value for t, value in enumerate(hits, 1)), F(0))
        self.assertEqual(F(out['hit_by_horizon_mass']), cumulative)
        self.assertEqual(F(out['right_censored_mass']), censored)
        self.assertEqual(cumulative + censored, 1)
        self.assertEqual(F(out['restricted_expected_observed_periods']), restricted)
        self.assertEqual(restricted, first_moment + len(hits) * censored)
        self.assertEqual(None if out['conditional_expected_hit_periods'] is None
                         else F(out['conditional_expected_hit_periods']),
                         first_moment / cumulative if cumulative else None)

    def test_complete_path_oracle_all_states_ages_and_short_horizons(self):
        matrices = (A, B, A, B, A, B, A)
        for origin in range(3):
            for weights in ((1,), (0, 1), (F(1, 4), F(1, 2), F(1, 4))):
                for horizon in range(5):
                    for target in range(3):
                        for threshold in range(1, 6):
                            with self.subTest(origin=origin, weights=weights, horizon=horizon,
                                              target=target, threshold=threshold):
                                out = duration_occupancy_first_passage(
                                    'EUN'[origin], weights, matrices, horizon,
                                    target_state='EUN'[target], threshold=threshold)
                                self.assert_law(out, *enumerate_first_hits(
                                    origin, weights, matrices, horizon, target, threshold))

    def test_fixed_horizon_joint_occupation_does_not_identify_hit_timing(self):
        # Both count three U periods and one E period, then end in E.
        # At age two initially: A follows U,U,E,U,E; B follows U,E,U,U,E.
        swap = ((0, 1, 0), (1, 0, 0), (0, 0, 1))
        exit_u = ((1, 0, 0), (1, 0, 0), (0, 0, 1))
        enter_u = ((0, 1, 0), (0, 1, 0), (0, 0, 1))
        a = ('U', (0, 1), (swap, IDENTITY, exit_u, IDENTITY, IDENTITY), 4)
        b = ('U', (0, 1), (enter_u, exit_u, IDENTITY, IDENTITY, IDENTITY), 4)
        self.assertEqual(duration_occupancy_distribution(*a), duration_occupancy_distribution(*b))
        self.assertEqual(duration_endpoint_occupancy_distribution(*a),
                         duration_endpoint_occupancy_distribution(*b))
        first = duration_occupancy_first_passage(*a, target_state='U', threshold=2)
        second = duration_occupancy_first_passage(*b, target_state='U', threshold=2)
        self.assert_law(first, [0, 1, 0, 0], 0)
        self.assert_law(second, [0, 0, 1, 0], 0)

    def test_returns_count_once_and_hit_paths_leave_the_risk_set(self):
        swap = ((0, 1, 0), (1, 0, 0), (0, 0, 1))
        out = duration_occupancy_first_passage('U', (1,), (swap,) * 6, 6,
                                              target_state='U', threshold=2)
        self.assert_law(out, [0, 0, 1, 0, 0, 0], 0)
        self.assertEqual([r['conditional_hit_hazard'] for r in out['first_passage_history']],
                         ['0', '0', '1', None, None, None])

    def test_zero_horizon_does_not_count_elapsed_age(self):
        for state in 'EUN':
            out = duration_occupancy_first_passage(state, (0,) * 11 + (1,), (), 0,
                                                  target_state=state, threshold=1)
            self.assert_law(out, [], 1)
            self.assertEqual(out['restricted_expected_observed_periods'], '0')

    def test_initial_period_counts_and_endpoint_does_not(self):
        swap = ((0, 1, 0), (1, 0, 0), (0, 0, 1))
        for target, expected in (('U', ([1], 0)), ('E', ([0], 1)), ('N', ([0], 1))):
            out = duration_occupancy_first_passage('U', (0, 1), (swap,) * 2, 1,
                                                  target_state=target, threshold=1)
            self.assert_law(out, *expected)

    def test_final_transition_does_not_change_the_first_passage_law(self):
        exit_u = ((1, 0, 0), (1, 0, 0), (0, 0, 1))
        a = ('U', (1,), (IDENTITY, IDENTITY, IDENTITY), 3)
        b = ('U', (1,), (IDENTITY, IDENTITY, exit_u), 3)
        self.assertNotEqual(duration_occupancy_distribution(*a)['endpoint_shares'],
                            duration_occupancy_distribution(*b)['endpoint_shares'])
        for target in 'EUN':
            for threshold in range(1, 5):
                self.assertEqual(duration_occupancy_first_passage(*a, target_state=target,
                                                                 threshold=threshold),
                                 duration_occupancy_first_passage(*b, target_state=target,
                                                                 threshold=threshold))

    def test_censoring_and_restricted_mean_are_not_mean_among_hits(self):
        first = ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
        out = duration_occupancy_first_passage('U', (1,), (first,) * 3, 3,
                                              target_state='E', threshold=1)
        self.assert_law(out, [0, F(1, 2), F(1, 4)], F(1, 4))
        self.assertEqual(out['restricted_expected_observed_periods'], '5/2')
        self.assertEqual(out['conditional_expected_hit_periods'], '7/3')

    def test_never_observed_and_above_horizon_thresholds_stay_censored(self):
        for target, threshold in (('E', 1), ('U', 12), ('N', 3)):
            out = duration_occupancy_first_passage('U', (1,), (IDENTITY,) * 4, 4,
                                                  target_state=target, threshold=threshold)
            self.assert_law(out, [0] * 4, 1)
            self.assertEqual(out['restricted_expected_observed_periods'], '4')
            self.assertIsNone(out['conditional_expected_hit_periods'])

    def test_mixture_probabilities_are_linear_but_hazards_reweight_risk(self):
        first = ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1))
        exit_u = ((1, 0, 0), (1, 0, 0), (0, 0, 1))
        matrices = (first, exit_u, IDENTITY, IDENTITY)
        weights = (F(1, 3), F(2, 3))
        mixed = duration_occupancy_first_passage('U', weights, matrices, 3,
                                                target_state='E', threshold=1)
        components = [duration_occupancy_first_passage('U', ages, matrices, 3,
                                                       target_state='E', threshold=1)
                      for ages in ((1,), (0, 1))]
        for t, row in enumerate(mixed['first_passage_history']):
            for field in ('at_risk_mass', 'first_hit_mass', 'cumulative_hit_mass', 'not_yet_hit_mass'):
                expected = sum(w * F(c['first_passage_history'][t][field])
                               for w, c in zip(weights, components))
                self.assertEqual(F(row[field]), expected)
        self.assert_law(mixed, [0, F(5, 6), F(1, 6)], 0)
        # At t=3 only initially young paths remain at risk: hazard is one,
        # not the original age-weighted average of group hazards.
        self.assertEqual(mixed['first_passage_history'][2]['conditional_hit_hazard'], '1')
        self.assertIsNone(components[1]['first_passage_history'][2]['conditional_hit_hazard'])

    def test_prefix_consistency_and_occupancy_tail_identity(self):
        weights, matrices = (F(1, 3), F(2, 3)), (A, B, A, B, A, B)
        for target in 'EUN':
            for threshold in range(1, 6):
                full = duration_occupancy_first_passage('U', weights, matrices, 5,
                                                       target_state=target, threshold=threshold)
                for horizon in range(6):
                    prefix = duration_occupancy_first_passage('U', weights, matrices, horizon,
                                                             target_state=target, threshold=threshold)
                    self.assertEqual(prefix['first_passage_history'], full['first_passage_history'][:horizon])
                    occupied = duration_occupancy_distribution('U', weights, matrices, horizon)
                    tail = (occupied['probability_at_least_state_periods']['EUN'.index(target)][threshold]
                            if threshold <= horizon else '0')
                    self.assertEqual(prefix['hit_by_horizon_mass'], tail)

    def test_maximum_age_horizon_and_all_thresholds(self):
        weights, matrices = (F(1, 12),) * 12, (A, B) * 11 + (A,)
        base = duration_occupancy_distribution('U', weights, matrices, 12)
        for target in 'EUN':
            for threshold in range(1, 13):
                out = duration_occupancy_first_passage('U', weights, matrices, 12,
                                                      target_state=target, threshold=threshold)
                self.assertEqual(out['hit_by_horizon_mass'],
                                 base['probability_at_least_state_periods']['EUN'.index(target)][threshold])
                self.assert_law(out, [F(r['first_hit_mass']) for r in out['first_passage_history']],
                                F(out['right_censored_mass']))

    def test_absorbing_state_trailing_zero_ages_and_maximum_threshold(self):
        out = duration_occupancy_first_passage('U', (1,) + (0,) * 11, (IDENTITY,) * 12, 12,
                                              target_state='U', threshold=12)
        self.assert_law(out, [0] * 11 + [1], 0)
        self.assertEqual(out['restricted_expected_observed_periods'], '12')

    def test_rare_hit_is_not_rounded_or_marked_undefined(self):
        rare = F(1, 2**127)
        matrix = ((1, 0, 0), (rare, 1 - rare, 0), (0, 0, 1))
        out = duration_occupancy_first_passage('U', (1,), (matrix,) * 2, 2,
                                              target_state='E', threshold=1)
        self.assert_law(out, [0, rare], 1 - rare)
        self.assertEqual(out['conditional_expected_hit_periods'], '2')

    def test_relabeling_and_exact_json_round_trip(self):
        original = duration_occupancy_first_passage('U', (F(1, 3), F(2, 3)), (A, B, A, B, A), 4,
                                                   target_state='E', threshold=2)
        self.assertEqual(json.loads(json.dumps(original)), original)
        for permutation in permutations(range(3)):
            matrices = [tuple(tuple(m[i][j] for j in permutation) for i in permutation)
                        for m in (A, B, A, B, A)]
            out = duration_occupancy_first_passage('EUN'[permutation.index(1)],
                                                  (F(1, 3), F(2, 3)), matrices, 4,
                                                  target_state='EUN'[permutation.index(0)], threshold=2)
            expected = dict(original, initial_state=out['initial_state'], target_state=out['target_state'])
            self.assertEqual(out, expected)

    def test_inputs_detached_and_existing_outputs_unchanged(self):
        weights = [F(1, 3), F(2, 3)]
        matrices = [[list(row) for row in m] for m in (A, B, A, B)]
        before = deepcopy((weights, matrices))
        apis = (prevalent_duration_labor, duration_occupancy_distribution,
                duration_endpoint_occupancy_distribution)
        old = [api('U', weights, matrices, 3) for api in apis]
        out = duration_occupancy_first_passage('U', weights, matrices, 3,
                                              target_state='E', threshold=2)
        self.assertEqual((weights, matrices), before)
        self.assertEqual([api('U', weights, matrices, 3) for api in apis], old)
        weights[0] = 0
        matrices[0][0][0] = 0
        self.assertEqual(out['initial_age_weights'], ['1/3', '2/3'])

    def test_invalid_target_and_threshold(self):
        for target in ('EU', 'X', '', 0, None, True):
            with self.subTest(target=target), self.assertRaises(ValueError):
                duration_occupancy_first_passage('U', (1,), (A,), 1,
                                                 target_state=target, threshold=1)
        for threshold in (0, -1, 13, True, 1.0, F(1), '1', None):
            with self.subTest(threshold=threshold), self.assertRaises(ValueError):
                duration_occupancy_first_passage('U', (1,), (A,), 1,
                                                 target_state='U', threshold=threshold)

    def test_shared_input_guards_even_when_hit_is_immediate_or_impossible(self):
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
                    duration_occupancy_first_passage(*args, target_state='U', threshold=threshold)


if __name__ == '__main__':
    unittest.main()
