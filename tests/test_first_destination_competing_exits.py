"""Path-enumeration checks for exits from the first destination spell."""
from fractions import Fraction as F
from itertools import product
import unittest

from institutional_lab.prevalent_duration_labor import prevalent_duration_labor


class FirstDestinationCompetingExitTests(unittest.TestCase):
    def test_exact_competing_exits_match_complete_paths(self):
        matrices = (
            ((F(1,2), F(1,2), 0), (F(1,3), F(1,3), F(1,3)), (0, F(1,4), F(3,4))),
            ((F(1,3), F(2,3), 0), (F(1,2), F(1,4), F(1,4)), (F(1,2), 0, F(1,2))),
        ) * 3
        weights = (F(1,4), F(1,2), F(1,4))
        for origin in range(3):
            result = prevalent_duration_labor('EUN'[origin], weights, matrices, 4)
            for t, actual in enumerate(result['first_exit_history'], 1):
                risk = [F(0)] * 3
                exits = [[F(0)] * 3 for _ in range(3)]
                cumulative = [[F(0)] * 3 for _ in range(3)]
                for initial_age, weight in enumerate(weights, 1):
                    for tail in product(range(3), repeat=t):
                        path = (origin,) + tail
                        age, p = initial_age, weight
                        for source, dest in zip(path, path[1:]):
                            p *= matrices[age-1][source][dest]
                            age = age + 1 if source == dest else 1
                        first = next((i for i in range(1, t+1) if path[i] != origin), None)
                        if first is None:
                            continue
                        d = path[first]
                        second = next((i for i in range(first+1, t+1) if path[i] != d), None)
                        if first < t and (second is None or second == t):
                            risk[d] += p
                        if second is not None:
                            cumulative[d][path[second]] += p
                            if second == t:
                                exits[d][path[second]] += p
                self.assertEqual(list(map(F, actual['first_destination_spell_risk_mass'])), risk)
                self.assertEqual([list(map(F, row)) for row in actual['first_destination_spell_exit_mass']], exits)
                self.assertEqual([list(map(F, row)) for row in actual['cumulative_first_destination_spell_exit_mass']], cumulative)
                hazards = actual['conditional_first_destination_spell_exit_hazards']
                self.assertEqual([list(map(F, row)) if row is not None else None for row in hazards],
                                 [[x / r for x in row] if r else None for row, r in zip(exits, risk)])
                for d in range(3):
                    self.assertEqual(sum(cumulative[d]) + F(actual['uninterrupted_first_destination_mass'][d]),
                                     F(actual['cumulative_destination_mass'][d]))
                    self.assertEqual(exits[d][d], 0)

    def test_entry_not_at_risk_until_next_step_and_return_not_recounted(self):
        # U -> E -> N -> U -> E. A return cannot restart the first E spell.
        cycle = ((0, 0, 1), (1, 0, 0), (0, 1, 0))
        rows = prevalent_duration_labor('U', (1,), (cycle,) * 4, 4)['first_exit_history']
        self.assertEqual(rows[0]['first_destination_spell_risk_mass'], ['0'] * 3)
        self.assertEqual(rows[0]['conditional_first_destination_spell_exit_hazards'], [None] * 3)
        self.assertEqual(rows[1]['first_destination_spell_risk_mass'], ['1', '0', '0'])
        self.assertEqual(rows[1]['first_destination_spell_exit_mass'][0], ['0', '0', '1'])
        self.assertEqual(rows[-1]['cumulative_first_destination_spell_exit_mass'][0], ['0', '0', '1'])
        self.assertEqual(rows[-1]['first_destination_spell_risk_mass'], ['0'] * 3)
        self.assertEqual(prevalent_duration_labor('U', (1,), (), 0)['first_exit_history'], [])


if __name__ == '__main__':
    unittest.main()
