import copy
from fractions import Fraction as F
from itertools import product
import unittest

from institutional_lab.bilateral_policy_competition import evaluate_bilateral_competition
from institutional_lab.policy_repeated_game import (
    solve_repeated_policy_game, evaluate_bilateral_repeated_competition)
from validation.bilateral_policy_competition.run_checks import residents

PROFILES = ('RR', 'RX', 'XR', 'XX')
UNIT = dict(lower='0', upper='1', lower_closed=True, upper_closed=False)


def plan(report, target, punishment):
    return next(p for p in report['plans'] if (p['target'], p['punishment']) == (target, punishment))


def contains(interval, delta):
    if interval is None:
        return False
    low, high = F(interval['lower']), F(interval['upper'])
    return (low <= delta <= high and (delta != low or interval['lower_closed'])
            and (delta != high or interval['upper_closed']))


class RepeatedPolicyTests(unittest.TestCase):
    def test_prisoners_dilemma_exact_patience_threshold(self):
        r = solve_repeated_policy_game(dict(RR=(3,3), RX=(0,5), XR=(5,0), XX=(1,1)))
        self.assertEqual(r['pure_nash_punishment_profiles'], ['XX'])
        p = plan(r, 'RR', 'XX')
        self.assertEqual(p['common_discount_interval'],
                         dict(lower='1/2', upper='1', lower_closed=True, upper_closed=False))
        for c in p['owner_incentive_constraints']:
            self.assertEqual((c['slack_at_zero'], c['slack_slope']), ('-2', '4'))
        self.assertEqual(plan(r, 'XX', 'XX')['common_discount_interval'], UNIT)

    def test_patient_deviation_can_seek_lucrative_punishment(self):
        r = solve_repeated_policy_game(dict(RR=(2,2), RX=(0,1), XR=(1,0), XX=(4,4)))
        self.assertEqual(r['pure_nash_punishment_profiles'], ['RR', 'XX'])
        p = plan(r, 'RR', 'XX')
        self.assertEqual(p['common_discount_interval'],
                         dict(lower='0', upper='1/3', lower_closed=True, upper_closed=True))
        for c in p['owner_incentive_constraints']:
            self.assertEqual((c['slack_at_zero'], c['slack_slope']), ('1', '-3'))

    def test_heterogeneous_feasible_does_not_imply_common_patience(self):
        r = solve_repeated_policy_game(dict(RR=(3,2), RX=(0,1), XR=(5,0), XX=(2,4)))
        p = plan(r, 'RR', 'XX')
        self.assertTrue(p['sustainable_for_some_discount_pair'])
        self.assertFalse(p['sustainable_for_some_common_discount'])
        self.assertIsNone(p['common_discount_interval'])
        domains = [c['discount_interval'] for c in p['owner_incentive_constraints']]
        self.assertEqual(domains, [dict(lower='2/3', upper='1', lower_closed=True, upper_closed=False),
                                  dict(lower='0', upper='1/3', lower_closed=True, upper_closed=True)])

    def test_discount_one_never_admitted(self):
        r = solve_repeated_policy_game(dict(RR=(1,1), RX=(0,2), XR=(2,0), XX=(1,1)))
        p = plan(r, 'RR', 'XX')
        self.assertFalse(p['sustainable_for_some_discount_pair'])
        self.assertTrue(all(c['discount_interval'] is None for c in p['owner_incentive_constraints']))

    def test_zero_only_discount_is_not_empty(self):
        r = solve_repeated_policy_game(dict(RR=(0,0), RX=(0,0), XR=(0,0), XX=(1,1)))
        p = plan(r, 'RR', 'XX')
        self.assertEqual(p['common_discount_interval'],
                         dict(lower='0', upper='0', lower_closed=True, upper_closed=True))
        self.assertTrue(p['sustainable_for_some_common_discount'])

    def test_zero_slope_negative_intercept_is_impossible(self):
        r = solve_repeated_policy_game(dict(RR=(0,0), RX=(0,1), XR=(1,0), XX=(1,1)))
        p = plan(r, 'RR', 'XX')
        self.assertFalse(p['sustainable_for_some_discount_pair'])
        self.assertEqual(p['owner_incentive_constraints'][0]['slack_slope'], '0')

    def test_all_ties_retain_all_sixteen_plans(self):
        r = solve_repeated_policy_game({p: (0,0) for p in PROFILES})
        self.assertEqual(r['pure_nash_punishment_profiles'], list(PROFILES))
        self.assertEqual(len(r['plans']), 16)
        for p in r['plans']:
            self.assertEqual(p['common_discount_interval'], UNIT)

    def test_no_pure_punishment_is_empty_family_not_no_equilibrium_claim(self):
        r = solve_repeated_policy_game(dict(RR=(1,-1), RX=(-1,1), XR=(-1,1), XX=(1,-1)))
        self.assertEqual(r['pure_nash_punishment_profiles'], [])
        self.assertEqual(r['plans'], [])
        self.assertIn('not that the repeated game has no equilibrium', ' '.join(r['limitations']))

    def test_small_games_against_direct_discounted_deviations(self):
        # Direct discounted continuation oracle, not the production linear solver.
        discounts = (F(0), F(1,4), F(1,2), F(3,4), F(9,10))
        for entries in product((-1, 1), repeat=8):
            game = {p: entries[2*j:2*j+2] for j,p in enumerate(PROFILES)}
            r = solve_repeated_policy_game(game)
            expected_pure = [p for p in PROFILES if all(
                game[p][i] >= game[('X' if p[0]=='R' else 'R')+p[1] if i==0
                                   else p[0]+('X' if p[1]=='R' else 'R')][i] for i in (0,1))]
            self.assertEqual(r['pure_nash_punishment_profiles'], expected_pure)
            self.assertEqual(len(r['plans']), 4*len(expected_pure))
            for p in r['plans']:
                for delta in discounts:
                    feasible = []
                    for i,c in enumerate(p['owner_incentive_constraints']):
                        obey = F(game[p['target']][i], 1)/(1-delta)
                        defect = game[c['deviation_profile']][i] + delta*F(game[p['punishment']][i],1)/(1-delta)
                        feasible.append(obey >= defect)
                        self.assertEqual(contains(c['discount_interval'],delta), obey >= defect)
                    self.assertEqual(contains(p['common_discount_interval'],delta), all(feasible))

    def test_positive_affine_transform_preserves_discount_domains(self):
        source = dict(RR=(3,2), RX=(0,1), XR=(5,0), XX=(2,4))
        changed = {p: (F(7,3)*x-99, F(2,5)*y+8) for p,(x,y) in source.items()}
        a,b = (solve_repeated_policy_game(g) for g in (source,changed))
        self.assertEqual(a['pure_nash_punishment_profiles'], b['pure_nash_punishment_profiles'])
        for p,q in zip(a['plans'],b['plans']):
            self.assertEqual(p['common_discount_interval'],q['common_discount_interval'])
            self.assertEqual([c['discount_interval'] for c in p['owner_incentive_constraints']],
                             [c['discount_interval'] for c in q['owner_incentive_constraints']])

    def test_bilateral_repeated_extraction_can_undo_one_shot_restraint(self):
        people = residents(4)
        args = dict(admission_slots=(1,1), extraction_gains=(3,3))
        r = evaluate_bilateral_repeated_competition(people, **args)
        self.assertEqual(r['continuation'], evaluate_bilateral_competition(people, **args))
        self.assertEqual(r['repeated_game']['pure_nash_punishment_profiles'], ['RR'])
        p = plan(r['repeated_game'], 'XX', 'RR')
        self.assertEqual(p['common_discount_interval'],
                         dict(lower='1/4', upper='1', lower_closed=True, upper_closed=False))
        idx = r['repeated_game']['plans'].index(p)
        self.assertEqual(r['plan_resident_target_minus_punishment_stage_utilities'][idx],
                         dict(resident_0='-4', resident_1='-4'))
        self.assertTrue(r['resident_state_resets_each_period'])
        self.assertFalse(r['empirical_data_used'])
        self.assertFalse(r['whole_society_validated'])

    def test_reciprocal_restraint_with_extraction_punishment_has_upper_bound(self):
        r = evaluate_bilateral_repeated_competition(residents(),
            admission_slots=(1,1), extraction_gains=(3,3))
        p = plan(r['repeated_game'], 'RR', 'XX')
        self.assertEqual(p['common_discount_interval'],
                         dict(lower='0', upper='1/4', lower_closed=True, upper_closed=True))

    def test_exposure_invariance_without_bias_and_zero_ties(self):
        args = dict(admission_slots=(1,1), extraction_gains=(3,3))
        a = evaluate_bilateral_repeated_competition(residents(4), **args)['repeated_game']
        b = evaluate_bilateral_repeated_competition(residents(4),exposures=(F(1,3),F(1,2)),**args)['repeated_game']
        self.assertEqual([p['common_discount_interval'] for p in a['plans']],
                         [p['common_discount_interval'] for p in b['plans']])
        z = evaluate_bilateral_repeated_competition(residents(),exposures=(0,0),**args)['repeated_game']
        self.assertEqual(len(z['plans']),16)
        self.assertTrue(all(p['common_discount_interval']==UNIT for p in z['plans']))

    def test_order_invariance_and_no_input_mutation(self):
        game = dict(RR=[3,3], RX=[0,5], XR=[5,0], XX=[1,1])
        original = copy.deepcopy(game)
        self.assertEqual(solve_repeated_policy_game(game), solve_repeated_policy_game(dict(reversed(list(game.items())))))
        self.assertEqual(game, original)
        people = residents(4)
        original = copy.deepcopy(people)
        args = dict(admission_slots=(1,1), extraction_gains=(3,3))
        self.assertEqual(evaluate_bilateral_repeated_competition(people,**args),
                         evaluate_bilateral_repeated_competition(list(reversed(people)),**args))
        self.assertEqual(people,original)

    def test_bad_schemas_and_inexact_values_fail_closed(self):
        zero = {p: (0,0) for p in PROFILES}
        for bad in (None, [], {}, dict(zero,other=(0,0)), {p:v for p,v in zero.items() if p!='RR'}):
            with self.assertRaises(ValueError): solve_repeated_policy_game(bad)
        for bad in (None, '00', (0,), (0,0,0), [True,0], [0.1,0], ['1/3',0], [object(),0]):
            with self.assertRaises(ValueError): solve_repeated_policy_game(dict(zero,RR=bad))
        with self.assertRaises(ValueError): solve_repeated_policy_game(dict(zero,RR=(1<<8192,0)))
        with self.assertRaises(ValueError):
            solve_repeated_policy_game(dict(zero,RR=(-(1<<8191),0),XR=(1<<8191,0)))


if __name__ == '__main__': unittest.main()
