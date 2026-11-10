import copy
from fractions import Fraction as F
import random
import unittest

from institutional_lab.stationary_duration_labor import stationary_duration_labor
from empirical.v24.stationary_duration_diagnostic import stationary_equivalence_witness


MATRIX = ((F(1, 2), F(1, 3), F(1, 6)),
          (F(1, 4), F(1, 2), F(1, 4)),
          (F(1, 3), F(1, 3), F(1, 3)))


class StationaryDurationTests(unittest.TestCase):
    def check_forward(self, matrices, result):
        ages = len(matrices)
        joint = [[F(v) for v in row] for row in result['state_age_class_joint']]
        following = [[F(0)] * ages for _ in range(3)]
        flows = [[F(0)] * 3 for _ in range(3)]
        for i in range(3):
            for a in range(ages):
                for j in range(3):
                    mass = joint[i][a] * matrices[a][i][j]
                    following[j][min(a + 1, ages - 1) if i == j else 0] += mass
                    flows[i][j] += mass
        self.assertEqual(following, joint)
        self.assertEqual(sum(map(sum, joint)), 1)
        self.assertEqual(flows, [[F(x) for x in row] for row in result['stationary_one_step_joint']])
        for i, state in enumerate('EUN'):
            entry = result['by_state'][state]
            self.assertEqual(sum(map(F, entry['conditional_age_class_weights'])), 1)
            for label, age_mass in (
                    ('new_spell', {1: F(1)}),
                    ('prevalent_spell', {a + 1: F(x) for a, x in
                                        enumerate(entry['conditional_age_class_weights'])})):
                # Keep uncapped exact ages in an independent survivor recurrence.
                expected = [F(1)]
                for _ in range(result['horizon']):
                    age_mass = {a + 1: m * matrices[min(a, ages) - 1][i][i]
                                for a, m in age_mass.items()}
                    expected.append(sum(age_mass.values()))
                self.assertEqual(expected, list(map(F, entry['no_first_exit_probability'][label])))

    def test_one_age_memoryless(self):
        r = stationary_duration_labor((MATRIX,))
        self.assertEqual(r['age_classes'], [dict(minimum_age=1, maximum_age=None)])
        self.assertEqual(r['implied_transition_matrix'], [[str(x) for x in row] for row in MATRIX])
        for i, s in enumerate('EUN'):
            b = r['by_state'][s]
            p = MATRIX[i][i]
            self.assertEqual(F(b['mean_new_spell_periods']), 1 / (1 - p))
            self.assertEqual(F(b['second_moment_new_spell_periods']), (1 + p) / (1 - p) ** 2)
            self.assertEqual(F(b['variance_new_spell_periods']), p / (1 - p) ** 2)
            self.assertEqual(F(b['mean_prevalent_age_periods']), 1 / (1 - p))
            for curve in b['no_first_exit_probability'].values():
                self.assertEqual(list(map(F, curve)), [p ** t for t in range(13)])
        self.check_forward((MATRIX,), r)

    def test_constant_schedule_aggregation(self):
        one = stationary_duration_labor((MATRIX,))
        twelve = stationary_duration_labor((MATRIX,) * 12)
        for key in ('state_shares', 'implied_transition_matrix', 'stationary_one_step_joint'):
            self.assertEqual(one[key], twelve[key])
        for state in 'EUN':
            for key in ('mean_new_spell_periods', 'second_moment_new_spell_periods',
                        'variance_new_spell_periods', 'mean_prevalent_age_periods',
                        'no_first_exit_probability'):
                self.assertEqual(one['by_state'][state][key], twelve['by_state'][state][key])
        self.check_forward((MATRIX,) * 12, twelve)

    def test_periodic_cycle_is_stationary_not_convergence(self):
        cycle = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
        r = stationary_duration_labor((cycle,))
        self.assertEqual(r['state_shares'], ['1/3'] * 3)
        for state in 'EUN':
            b = r['by_state'][state]
            self.assertEqual(b['mean_new_spell_periods'], '1')
            self.assertEqual(b['variance_new_spell_periods'], '0')
            self.assertEqual(b['no_first_exit_probability']['new_spell'], ['1'] + ['0'] * 12)
        self.check_forward((cycle,), r)

    def test_unreachable_tail_and_initial_certain_stays(self):
        cycle = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
        identity = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
        matrices = (identity, cycle, MATRIX)
        r = stationary_duration_labor(matrices)
        for state in 'EUN':
            b = r['by_state'][state]
            self.assertEqual(b['mean_new_spell_periods'], '2')
            self.assertEqual(b['second_moment_new_spell_periods'], '4')
            self.assertEqual(b['variance_new_spell_periods'], '0')
            self.assertEqual(b['mean_prevalent_age_periods'], '3/2')
            self.assertEqual(b['conditional_age_class_weights'], ['1/2', '1/2', '0'])
            self.assertEqual(b['no_first_exit_probability']['new_spell'], ['1', '1'] + ['0'] * 11)
            self.assertEqual(b['no_first_exit_probability']['prevalent_spell'], ['1', '1/2'] + ['0'] * 11)
        self.check_forward(matrices, r)

    def test_random_age_specific_destination_schedules(self):
        rng = random.Random(948271)
        for ages in (1, 2, 3, 7, 12):
            for _ in range(5):
                matrices = []
                for _ in range(ages):
                    rows = []
                    for _ in range(3):
                        counts = [rng.randrange(1, 20) for _ in range(3)]
                        rows.append(tuple(F(x, sum(counts)) for x in counts))
                    matrices.append(tuple(rows))
                r = stationary_duration_labor(matrices)
                self.check_forward(matrices, r)
                for b in r['by_state'].values():
                    self.assertGreaterEqual(F(b['variance_new_spell_periods']), 0)
                    self.assertGreaterEqual(F(b['mean_prevalent_age_periods']), 1)
                    self.assertEqual(F(b['second_moment_new_spell_periods']),
                                     2 * F(b['mean_prevalent_age_periods']) * F(b['mean_new_spell_periods'])
                                     - F(b['mean_new_spell_periods']))

    def test_witness_algebra(self):
        result = stationary_equivalence_witness(MATRIX)
        for label, c in result['cases'].items():
            matrices = [[[F(x) for x in row] for row in m] for m in c['age_matrices']]
            self.check_forward(matrices, c)
            for i, s in enumerate('EUN'):
                p = MATRIX[i][i]
                b = c['by_state'][s]
                self.assertEqual(F(b['mean_new_spell_periods']), 1 / (1 - p))
                self.assertEqual(b['conditional_age_class_weights'], [str(1 - p), str(p)])
                for t in range(1, 13):
                    entrant = p**t if label == 'constant' else p / 2 * ((1 + p) / 2)**(t - 1)
                    prevalent = p**t if label == 'constant' else p * ((1 + p) / 2)**(t - 1)
                    self.assertEqual(F(b['no_first_exit_probability']['new_spell'][t]), entrant)
                    self.assertEqual(F(b['no_first_exit_probability']['prevalent_spell'][t]), prevalent)
            for i, s in enumerate('EUN'):
                p = MATRIX[i][i]
                self.assertEqual(F(result['early_exit_minus_constant'][s]['prevalent_two_step_survival']),
                                 p * (1 - p) / 2)

    def test_zero_horizon_and_immutability(self):
        matrices = [[list(row) for row in MATRIX]]
        original = copy.deepcopy(matrices)
        r = stationary_duration_labor(matrices, 0)
        self.assertEqual(matrices, original)
        for b in r['by_state'].values():
            self.assertEqual(b['no_first_exit_probability'], dict(new_spell=['1'], prevalent_spell=['1']))
        matrices[0][0][0] = 0
        self.assertEqual(r['age_matrices'][0][0][0], '1/2')

    def test_invalid_shapes_types_and_normalization(self):
        for value in (None, [], [MATRIX] * 13, (m for m in [MATRIX]), [None], [[(1, 0, 0)] * 2]):
            with self.subTest(value=str(value)), self.assertRaises(ValueError):
                stationary_duration_labor(value)
        for row in ((.5, F(1, 3), F(1, 6)), (True, 0, 0), ('1/2', F(1, 3), F(1, 6)),
                    (F(-1, 2), 1, F(1, 2)), (F(1, 2), F(1, 3), F(1, 5)),
                    (F(1, 2**128), 1-F(1, 2**128), 0), (1, 0)):
            with self.subTest(row=row), self.assertRaises(ValueError):
                stationary_duration_labor(((row, MATRIX[1], MATRIX[2]),))
        for horizon in (-1, 13, True, 1.0, '1'):
            with self.subTest(horizon=horizon), self.assertRaises(ValueError):
                stationary_duration_labor((MATRIX,), horizon)

    def test_reject_absorbing_tail_and_reducibility(self):
        for matrix in (((1, 0, 0), (0, 0, 1), (1, 0, 0)),
                       ((0, 1, 0), (1, 0, 0), (1, 0, 0))):
            with self.assertRaises(ValueError):
                stationary_duration_labor((matrix,))
        # The API deliberately rejects even an unreachable non-exiting tail.
        with self.assertRaises(ValueError):
            stationary_duration_labor((((0, 1, 0), (0, 0, 1), (1, 0, 0)),
                                       ((1, 0, 0), (0, 1, 0), (0, 0, 1))))
        for matrix in (None, MATRIX[:2], ((0, 1, 0), MATRIX[1], MATRIX[2]),
                       ((1, 0, 0), MATRIX[1], MATRIX[2])):
            with self.assertRaises(ValueError):
                stationary_equivalence_witness(matrix)


if __name__ == '__main__':
    unittest.main()
