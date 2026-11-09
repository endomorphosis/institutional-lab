"""Independent first-exit checks for fixed initial-age groups."""
from fractions import Fraction as F
from itertools import product
import unittest

from institutional_lab.prevalent_duration_labor import prevalent_duration_labor


class InitialAgeFirstExitTests(unittest.TestCase):
    def test_groups_match_complete_paths_for_every_initial_state(self):
        a = ((F(1, 2), F(1, 2), 0), (F(1, 3), F(1, 3), F(1, 3)),
             (0, F(1, 4), F(3, 4)))
        b = ((F(1, 3), F(2, 3), 0), (F(1, 2), F(1, 4), F(1, 4)),
             (F(1, 2), 0, F(1, 2)))
        matrices = (a, b) * 3
        weights = (F(1, 4), 0, F(3, 4), 0)
        for origin in range(3):
            out = prevalent_duration_labor('EUN'[origin], weights, matrices, 4)
            for t, record in enumerate(out['first_exit_history'], 1):
                groups = record['initial_age_groups']
                self.assertEqual(len(groups), len(weights))
                for initial_age, (weight, group) in enumerate(zip(weights, groups), 1):
                    with self.subTest(origin=origin, step=t, initial_age=initial_age):
                        risk = survivor = F(0)
                        exits = [F(0)] * 3
                        cumulative = [F(0)] * 3
                        # Enumerate full paths independently of the survivor
                        # recurrence; exits followed by returns stay classified.
                        if weight:
                            for tail in product(range(3), repeat=t):
                                path = (origin,) + tail
                                age, probability = initial_age, weight
                                for source, destination in zip(path, path[1:]):
                                    probability *= matrices[age - 1][source][destination]
                                    age = age + 1 if source == destination else 1
                                first = next((i for i in range(1, t + 1)
                                              if path[i] != origin), None)
                                if all(state == origin for state in path[:-1]):
                                    risk += probability
                                if first is None:
                                    survivor += probability
                                else:
                                    cumulative[path[first]] += probability
                                    if first == t:
                                        exits[path[first]] += probability
                        self.assertEqual(group['initial_age'], initial_age)
                        self.assertEqual(F(group['initial_mass']), weight)
                        self.assertEqual(F(group['pre_transition_risk_mass']), risk)
                        self.assertEqual(F(group['uninterrupted_mass']), survivor)
                        self.assertEqual(list(map(F, group['destination_mass'])), exits)
                        self.assertEqual(list(map(F, group['cumulative_destination_mass'])), cumulative)
                        for field, expected in (
                                ('conditional_destination_hazards',
                                 [value / risk for value in exits] if risk else None),
                                ('conditional_cumulative_exit_incidence',
                                 [value / weight for value in cumulative] if weight else None)):
                            actual = group[field]
                            self.assertEqual(list(map(F, actual)) if actual is not None else None,
                                             expected)
                        actual_survival = group['conditional_survival']
                        self.assertEqual(F(actual_survival) if actual_survival is not None else None,
                                         survivor / weight if weight else None)
                        self.assertEqual(sum(cumulative) + survivor, weight)
                        self.assertEqual(cumulative[origin], 0)
                for group_field, pooled_field in (
                        ('pre_transition_risk_mass', 'at_risk_mass'),
                        ('uninterrupted_mass', 'uninterrupted_initial_state')):
                    self.assertEqual(sum(F(group[group_field]) for group in groups),
                                     F(record[pooled_field]))
                for field in ('destination_mass', 'cumulative_destination_mass'):
                    self.assertEqual([sum(F(group[field][d]) for group in groups) for d in range(3)],
                                     list(map(F, record[field])))

    def test_exact_competing_example_and_different_pooling_denominators(self):
        # U's stay probability changes with age. E and N are absorbing.
        matrices = (
            ((1, 0, 0), (F(1, 2), F(1, 2), 0), (0, 0, 1)),
            ((1, 0, 0), (0, F(3, 4), F(1, 4)), (0, 0, 1)),
            ((1, 0, 0), (F(1, 4), F(1, 4), F(1, 2)), (0, 0, 1)),
        )
        first, second = prevalent_duration_labor(
            'U', (F(1, 4), F(3, 4)), matrices, 2)['first_exit_history']
        young, old = second['initial_age_groups']
        self.assertEqual(young, dict(
            initial_age=1, initial_mass='1/4', pre_transition_risk_mass='1/8',
            destination_mass=['0', '0', '1/32'],
            conditional_destination_hazards=['0', '0', '1/4'],
            cumulative_destination_mass=['1/8', '0', '1/32'],
            conditional_cumulative_exit_incidence=['1/2', '0', '1/8'],
            uninterrupted_mass='3/32', conditional_survival='3/8'))
        self.assertEqual(old, dict(
            initial_age=2, initial_mass='3/4', pre_transition_risk_mass='9/16',
            destination_mass=['9/64', '0', '9/32'],
            conditional_destination_hazards=['1/4', '0', '1/2'],
            cumulative_destination_mass=['9/64', '0', '15/32'],
            conditional_cumulative_exit_incidence=['3/16', '0', '5/8'],
            uninterrupted_mass='9/64', conditional_survival='3/16'))
        self.assertEqual(second['conditional_destination_hazards'], ['9/44', '0', '5/11'])
        self.assertEqual(second['cumulative_destination_mass'], ['17/64', '0', '1/2'])
        for d in range(3):
            groups = second['initial_age_groups']
            hazard = sum(F(g['pre_transition_risk_mass']) *
                         F(g['conditional_destination_hazards'][d]) for g in groups)
            self.assertEqual(hazard / F(second['at_risk_mass']),
                             F(second['conditional_destination_hazards'][d]))
            incidence = sum(F(g['initial_mass']) *
                            F(g['conditional_cumulative_exit_incidence'][d]) for g in groups)
            self.assertEqual(incidence, F(second['cumulative_destination_mass'][d]))
        naive_hazard = sum(F(g['initial_mass']) * F(g['conditional_destination_hazards'][0])
                           for g in second['initial_age_groups'])
        self.assertNotEqual(naive_hazard, F(second['conditional_destination_hazards'][0]))
        # Later cumulative updates must not mutate earlier snapshots.
        self.assertEqual(first['initial_age_groups'][0]['cumulative_destination_mass'], ['1/8', '0', '0'])
        self.assertEqual(first['initial_age_groups'][1]['cumulative_destination_mass'], ['0', '0', '3/16'])

    def test_zero_groups_and_exhausted_groups_are_distinct_after_returns(self):
        # U -> E -> N -> U -> E does not replenish the original U risk set.
        cycle = ((0, 0, 1), (1, 0, 0), (0, 1, 0))
        out = prevalent_duration_labor('U', (0, 1, 0), (cycle,) * 5, 4)
        for t, record in enumerate(out['first_exit_history'], 1):
            empty, full, trailing = record['initial_age_groups']
            for group in (empty, trailing):
                self.assertEqual(group['initial_mass'], '0')
                self.assertEqual(group['pre_transition_risk_mass'], '0')
                self.assertEqual(group['destination_mass'], ['0'] * 3)
                self.assertEqual(group['cumulative_destination_mass'], ['0'] * 3)
                self.assertIsNone(group['conditional_destination_hazards'])
                self.assertIsNone(group['conditional_cumulative_exit_incidence'])
                self.assertIsNone(group['conditional_survival'])
            self.assertEqual(full['initial_age'], 2)
            self.assertEqual(full['conditional_cumulative_exit_incidence'], ['1', '0', '0'])
            self.assertEqual(full['conditional_survival'], '0')
            self.assertEqual(full['destination_mass'], ['1', '0', '0'] if t == 1 else ['0'] * 3)
            self.assertEqual(full['conditional_destination_hazards'], ['1', '0', '0'] if t == 1 else None)
            self.assertEqual(full['pre_transition_risk_mass'], '1' if t == 1 else '0')
        self.assertEqual(out['history'][2]['state_shares'], ['0', '1', '0'])

    def test_absorbing_and_trailing_zero_groups_need_no_extra_matrices(self):
        identity = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
        # Age-12 zero weight does not require an age-12 matrix at step one.
        groups = prevalent_duration_labor(
            'N', (1,) + (0,) * 11, (identity,), 1)['first_exit_history'][0]['initial_age_groups']
        self.assertEqual(len(groups), 12)
        self.assertEqual(groups[0]['conditional_destination_hazards'], ['0'] * 3)
        self.assertEqual(groups[0]['conditional_cumulative_exit_incidence'], ['0'] * 3)
        self.assertEqual(groups[0]['conditional_survival'], '1')
        self.assertTrue(all(g['conditional_survival'] is None for g in groups[1:]))
        out = prevalent_duration_labor('E', (1,) + (0,) * 11, (), 0)
        self.assertEqual(out['first_exit_history'], [])
        self.assertEqual(out['history'], [])

    def test_group_age_products_maximum_bounds_and_monotone_incidence(self):
        matrices = tuple(((1, 0, 0), (F(age, age + 2), F(1, age + 2), F(1, age + 2)),
                          (0, 0, 1)) for age in range(1, 24))
        weights = (F(1, 4),) + (0,) * 10 + (F(3, 4),)
        out = prevalent_duration_labor('U', weights, matrices, 12)
        previous = [F(weight) for weight in weights]
        prior_incidence = [[F(0)] * 3 for _ in weights]
        for t, record in enumerate(out['first_exit_history'], 1):
            for i, group in enumerate(record['initial_age_groups']):
                self.assertEqual(F(group['pre_transition_risk_mass']), previous[i])
                if weights[i]:
                    current_age = i + t
                    self.assertEqual(list(map(F, group['conditional_destination_hazards'])),
                                     [F(current_age, current_age + 2), 0, F(1, current_age + 2)])
                    current = previous[i] / (current_age + 2)
                    self.assertEqual(F(group['uninterrupted_mass']), current)
                    incidence = list(map(F, group['conditional_cumulative_exit_incidence']))
                    self.assertEqual(sum(incidence) + F(group['conditional_survival']), 1)
                    self.assertTrue(all(a <= b for a, b in zip(prior_incidence[i], incidence)))
                    prior_incidence[i] = incidence
                    previous[i] = current
        with self.assertRaises(ValueError):
            prevalent_duration_labor('U', weights, matrices[:-1], 12)

    def test_group_conditionals_do_not_depend_on_other_initial_age_weights(self):
        a = ((F(1, 2), F(1, 2), 0), (F(1, 3), F(1, 3), F(1, 3)),
             (0, F(1, 4), F(3, 4)))
        b = ((F(1, 3), F(2, 3), 0), (F(1, 2), F(1, 4), F(1, 4)),
             (F(1, 2), 0, F(1, 2)))
        matrices = (a, b) * 3
        weights = (F(1, 4), 0, F(3, 4))
        for origin in 'EUN':
            mixed = prevalent_duration_labor(origin, weights, matrices, 4)
            for i in (0, 2):
                pure = prevalent_duration_labor(origin, (0,) * i + (1,), matrices, 4)
                for mix_record, pure_record in zip(mixed['first_exit_history'], pure['first_exit_history']):
                    group = mix_record['initial_age_groups'][i]
                    reference = pure_record['initial_age_groups'][i]
                    for field in ('conditional_destination_hazards',
                                  'conditional_cumulative_exit_incidence', 'conditional_survival'):
                        self.assertEqual(group[field], reference[field])
                    for field in ('pre_transition_risk_mass', 'uninterrupted_mass'):
                        self.assertEqual(F(group[field]), weights[i] * F(reference[field]))
                    for field in ('destination_mass', 'cumulative_destination_mass'):
                        self.assertEqual(list(map(F, group[field])),
                                         [weights[i] * F(value) for value in reference[field]])

    def test_full_run_prefixes_preserve_all_history_snapshots(self):
        m = ((F(1, 2), F(1, 3), F(1, 6)), (F(1, 4), F(1, 2), F(1, 4)),
             (F(1, 3), F(1, 3), F(1, 3)))
        weights = (F(1, 4), F(3, 4), 0)
        full = prevalent_duration_labor('U', weights, (m,) * 6, 5)
        for horizon in range(6):
            prefix = prevalent_duration_labor('U', weights, (m,) * 6, horizon)
            self.assertEqual(prefix['first_exit_history'], full['first_exit_history'][:horizon])


if __name__ == '__main__':
    unittest.main()
