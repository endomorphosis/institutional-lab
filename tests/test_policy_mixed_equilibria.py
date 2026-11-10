import copy
from fractions import Fraction as F
from itertools import product
import unittest

from institutional_lab.bilateral_policy_competition import evaluate_bilateral_competition
from institutional_lab.policy_mixed_equilibria import (
    solve_two_policy_game, evaluate_bilateral_mixed_competition)
from validation.bilateral_policy_competition.run_checks import residents


def contains(cell, p, q):
    for value, interval in zip((p, q), cell['extraction_probability_intervals']):
        low, high = F(interval['lower']), F(interval['upper'])
        if not low <= value <= high:
            return False
        if value == low and not interval['lower_closed']:
            return False
        if value == high and not interval['upper_closed']:
            return False
    return True


class PolicyMixedEquilibriaTests(unittest.TestCase):
    def test_coordination_complete_set_and_exact_payoffs(self):
        result = evaluate_bilateral_mixed_competition(residents(),
            admission_slots=(1, 1), extraction_gains=(3, 3))
        cells = result['nash_set']['equilibrium_cells']
        self.assertEqual(result['nash_set']['pure_nash_profiles'], ['RR', 'XX'])
        self.assertFalse(result['nash_set']['has_continuum'])
        self.assertEqual(len(cells), 3)
        mixed = cells[-1]['point_outcome']
        self.assertEqual(mixed['extraction_probabilities'], ['1/3', '1/3'])
        self.assertEqual(mixed['profile_probabilities'],
                         dict(RR='4/9', RX='2/9', XR='2/9', XX='1/9'))
        self.assertEqual(mixed['expected_owner_payoffs'], ['13/3', '13/3'])
        self.assertEqual(result['continuation'], evaluate_bilateral_competition(
            residents(), admission_slots=(1, 1), extraction_gains=(3, 3)))
        self.assertFalse(result['whole_society_validated'])

    def test_no_pure_matching_pennies(self):
        report = solve_two_policy_game(dict(RR=(1,-1), RX=(-1,1), XR=(-1,1), XX=(1,-1)))
        self.assertEqual(report['pure_nash_profiles'], [])
        self.assertEqual(len(report['equilibrium_cells']), 1)
        outcome = report['equilibrium_cells'][0]['point_outcome']
        self.assertEqual(outcome['extraction_probabilities'], ['1/2', '1/2'])
        self.assertEqual(outcome['expected_owner_payoffs'], ['0', '0'])

    def test_zero_game_is_entire_square_without_overlap(self):
        report = solve_two_policy_game({p: (0, 0) for p in ('RR','RX','XR','XX')})
        self.assertTrue(report['has_continuum'])
        cells = report['equilibrium_cells']
        self.assertEqual(len(cells), 9)
        self.assertEqual(sorted(c['dimension'] for c in cells), [0,0,0,0,1,1,1,1,2])
        for p, q in product((F(0),F(1,7),F(1,2),F(1)), repeat=2):
            self.assertEqual(sum(contains(c,p,q) for c in cells), 1)
        for cell in cells:
            self.assertEqual('point_outcome' in cell, cell['dimension'] == 0)

    def test_boundary_continuum_includes_half_and_excludes_support_edges(self):
        report = solve_two_policy_game(dict(RR=(0,0), RX=(0,0), XR=(-1,0), XX=(1,0)))
        cells = report['equilibrium_cells']
        self.assertTrue(report['has_continuum'])
        for p, q in product((F(0),F(1,4),F(1,2),F(3,4),F(1)), repeat=2):
            expected = (p == 0 and q <= F(1,2)) or (p == 1 and q >= F(1,2)) or q == F(1,2)
            self.assertEqual(sum(contains(c,p,q) for c in cells), int(expected))
        cell = next(c for c in cells if c['supports'] == [['R'],['R','X']])
        self.assertEqual(cell['extraction_probability_intervals'][1],
            dict(lower='0', upper='1/2', lower_closed=False, upper_closed=True))

    def test_strict_dominance_has_one_pure_equilibrium(self):
        report = solve_two_policy_game(dict(RR=(-2,3), RX=(-4,2), XR=(-1,4), XX=(-3,3)))
        self.assertEqual(report['pure_nash_profiles'], ['XR'])
        self.assertEqual(len(report['equilibrium_cells']), 1)

    def test_semimixed_interval(self):
        report = solve_two_policy_game(dict(RR=(0,0), RX=(0,1), XR=(0,0), XX=(0,1)))
        self.assertEqual(report['pure_nash_profiles'], ['RX','XX'])
        self.assertTrue(report['has_continuum'])
        self.assertEqual(len(report['equilibrium_cells']), 3)
        for p in (F(0),F(1,2),F(1)):
            self.assertEqual(sum(contains(c,p,F(1)) for c in report['equilibrium_cells']), 1)

    def test_exhaustive_endpoint_games_against_pointwise_best_responses(self):
        grid = (F(0), F(1,4), F(1,3), F(1,2), F(2,3), F(3,4), F(1))
        for a,b,c,d in product(range(-2,3), repeat=4):
            report = solve_two_policy_game(dict(RR=(0,0), RX=(0,c), XR=(a,0), XX=(b,d)))
            for p,q in product(grid, repeat=2):
                delta0, delta1 = (1-q)*a+q*b, (1-p)*c+p*d
                # No positive-probability chosen action may be worse.
                expected = ((p == 1 or delta0 <= 0) and (p == 0 or delta0 >= 0)
                            and (q == 1 or delta1 <= 0) and (q == 0 or delta1 >= 0))
                self.assertEqual(sum(contains(cell,p,q) for cell in report['equilibrium_cells']),
                                 int(expected), (a,b,c,d,p,q))

    def test_positive_affine_changes_preserve_set(self):
        source = dict(RR=(4,4), RX=(5,3), XR=(3,5), XX=(7,7))
        shifted = {p: (F(x[0],7)-17, F(9,5)*x[1]+3) for p,x in source.items()}
        left, right = (solve_two_policy_game(p)['equilibrium_cells'] for p in (source,shifted))
        self.assertEqual([{k:v for k,v in c.items() if k != 'point_outcome'} for c in left],
                         [{k:v for k,v in c.items() if k != 'point_outcome'} for c in right])

    def test_order_invariance_and_no_input_mutation(self):
        game = dict(RR=[4,4], RX=[5,3], XR=[3,5], XX=[7,7])
        before = copy.deepcopy(game)
        self.assertEqual(solve_two_policy_game(game), solve_two_policy_game(dict(reversed(list(game.items())))))
        self.assertEqual(game, before)
        people = residents()
        before_people = copy.deepcopy(people)
        args = dict(admission_slots=(1,1), extraction_gains=(3,3))
        self.assertEqual(evaluate_bilateral_mixed_competition(people,**args),
                         evaluate_bilateral_mixed_competition(list(reversed(people)),**args))
        self.assertEqual(people, before_people)

    def test_bad_schemas_and_inexact_inputs_fail_closed(self):
        zero = {p:(0,0) for p in ('RR','RX','XR','XX')}
        for bad in (None, [], {}, dict(zero, other=(0,0)), {k:v for k,v in zero.items() if k != 'RR'}):
            with self.assertRaises(ValueError): solve_two_policy_game(bad)
        for bad in (None, '00', (0,), (0,0,0), [True,0], [0.1,0], ['1/3',0], [object(),0]):
            with self.assertRaises(ValueError): solve_two_policy_game(dict(zero, RR=bad))
        with self.assertRaises(ValueError):
            solve_two_policy_game(dict(zero, RR=(1 << 8192,0)))
        # Valid-sized operands can overflow the arithmetic budget.
        with self.assertRaises(ValueError):
            solve_two_policy_game(dict(zero, RR=(-(1 << 8191),0), XR=(1 << 8191,0)))


if __name__ == '__main__':
    unittest.main()
