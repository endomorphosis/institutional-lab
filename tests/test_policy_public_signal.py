import copy
from fractions import Fraction as F
from itertools import product
import unittest

from institutional_lab.bilateral_policy_competition import evaluate_bilateral_competition
from institutional_lab.policy_public_signal import (
    solve_public_signal_policy_game, evaluate_bilateral_public_signal_competition)
from institutional_lab.policy_repeated_game import solve_repeated_policy_game
from validation.bilateral_policy_competition.run_checks import residents

PROFILES = ('RR', 'RX', 'XR', 'XX')
UNIT = dict(lower='0', upper='1', lower_closed=True, upper_closed=False)
PD = dict(RR=(3,3), RX=(0,5), XR=(5,0), XX=(1,1))


def plan(report, target, punishment):
    return next(p for p in report['plans'] if (p['target'],p['punishment'])==(target,punishment))


def contains(interval, delta):
    if interval is None:
        return False
    low, high = F(interval['lower']), F(interval['upper'])
    return low <= delta <= high and (delta != high or interval['upper_closed'])


class PublicSignalTests(unittest.TestCase):
    def test_perfect_detection_recovers_each_target_in_existing_solver(self):
        games = (PD, dict(RR=(3,2), RX=(0,1), XR=(5,0), XX=(2,4)),
                 {p:(0,0) for p in PROFILES})
        for game in games:
            old = solve_repeated_policy_game(game)
            for target in PROFILES:
                alarms = {p:int(p!=target) for p in PROFILES}
                new = solve_public_signal_policy_game(game,alarm_probabilities=alarms)
                for p in old['plans']:
                    if p['target'] != target: continue
                    q = plan(new,target,p['punishment'])
                    self.assertEqual(p['common_discount_interval'],q['common_discount_interval'])
                    for a,b in zip(p['owner_incentive_constraints'],q['owner_incentive_constraints']):
                        self.assertEqual(a['discount_interval'],b['discount_interval'])
                        self.assertEqual(a['slack_at_zero'],b['scaled_slack_at_zero'])
                        self.assertEqual(a['slack_slope'],b['scaled_slack_slope'])

    def test_false_alarms_raise_collusion_threshold_and_end_target_state(self):
        alarms = dict(RR=F(4,5),RX=F(4,5),XR=F(4,5),XX=F(1,10))
        report = evaluate_bilateral_public_signal_competition(residents(4),
            admission_slots=(1,1),extraction_gains=(3,3),alarm_probabilities=alarms)
        p = plan(report['public_signal_game'],'XX','RR')
        self.assertEqual(p['common_discount_interval'],dict(lower='1/3',upper='1',lower_closed=True,upper_closed=False))
        self.assertEqual([x['scaled_slack_slope'] for x in p['owner_incentive_constraints']],['3','3'])
        duration = p['target_state_duration_under_obedience']
        self.assertEqual(duration['expected_episodes_including_initial'],'10')
        self.assertFalse(duration['expectation_is_infinite'])
        self.assertEqual(duration['eventual_alarm_probability'],'1')
        idx = report['public_signal_game']['plans'].index(p)
        self.assertEqual(report['plan_resident_target_minus_punishment_stage_utilities'][idx],
                         dict(resident_0='-4',resident_1='-4'))

    def test_informative_signal_can_be_too_weak_for_any_discount(self):
        alarms = dict(RR=F(2,5),RX=F(2,5),XR=F(2,5),XX=F(3,10))
        report = evaluate_bilateral_public_signal_competition(residents(4),
            admission_slots=(1,1),extraction_gains=(3,3),alarm_probabilities=alarms)
        p = plan(report['public_signal_game'],'XX','RR')
        self.assertIsNone(p['common_discount_interval'])
        self.assertEqual([x['scaled_slack_slope'] for x in p['owner_incentive_constraints']],['1','1'])
        self.assertFalse(p['sustainable_for_some_discount_pair'])

    def test_uninformative_signal_supports_only_stage_nash_targets(self):
        for q in (F(0), F(1,3), F(1)):
            for game in (PD,dict(RR=(2,2),RX=(0,1),XR=(1,0),XX=(4,4))):
                report=solve_public_signal_policy_game(game,alarm_probabilities={p:q for p in PROFILES})
                for p in report['plans']:
                    self.assertEqual(p['common_discount_interval'],
                        UNIT if p['target'] in report['pure_nash_punishment_profiles'] else None)

    def test_reversed_signal_rewards_deviation_instead_of_detecting_it(self):
        report=solve_public_signal_policy_game(PD,alarm_probabilities=dict(RR=1,RX=0,XR=0,XX=1))
        self.assertIsNone(plan(report,'RR','XX')['common_discount_interval'])

    def test_upper_bound_and_singleton_zero_are_retained(self):
        alarms=dict(RR=0,RX=F(1,2),XR=F(1,2),XX=0)
        report=solve_public_signal_policy_game(dict(RR=(2,2),RX=(0,1),XR=(1,0),XX=(4,4)),alarm_probabilities=alarms)
        self.assertEqual(plan(report,'RR','XX')['common_discount_interval'],
            dict(lower='0',upper='1/2',lower_closed=True,upper_closed=True))
        report=solve_public_signal_policy_game(dict(RR=(0,0),RX=(0,0),XR=(0,0),XX=(1,1)),alarm_probabilities=alarms)
        self.assertEqual(plan(report,'RR','XX')['common_discount_interval'],
            dict(lower='0',upper='0',lower_closed=True,upper_closed=True))

    def test_heterogeneous_patience_can_exist_without_common_patience(self):
        report=solve_public_signal_policy_game(dict(RR=(3,2),RX=(0,1),XR=(5,0),XX=(2,4)),
            alarm_probabilities=dict(RR=0,RX=1,XR=1,XX=1))
        p=plan(report,'RR','XX')
        self.assertTrue(p['sustainable_for_some_discount_pair'])
        self.assertIsNone(p['common_discount_interval'])

    def test_always_and_never_alarm_duration_endpoints(self):
        for q,expectation,eventual in ((0,None,'0'),(1,'1','1')):
            report=solve_public_signal_policy_game(PD,alarm_probabilities={p:q for p in PROFILES})
            for p in report['plans']:
                duration=p['target_state_duration_under_obedience']
                self.assertEqual(duration['expected_episodes_including_initial'],expectation)
                self.assertEqual(duration['expectation_is_infinite'],q==0)
                self.assertEqual(duration['eventual_alarm_probability'],eventual)

    def test_all_indifference_retains_sixteen_plans(self):
        report=solve_public_signal_policy_game({p:(0,0) for p in PROFILES},
            alarm_probabilities=dict(RR=0,RX=F(1,3),XR=F(2,3),XX=1))
        self.assertEqual(len(report['plans']),16)
        self.assertTrue(all(p['common_discount_interval']==UNIT for p in report['plans']))

    def test_no_pure_punishment_leaves_only_this_family_empty(self):
        report=solve_public_signal_policy_game(dict(RR=(1,-1),RX=(-1,1),XR=(-1,1),XX=(1,-1)),
            alarm_probabilities={p:0 for p in PROFILES})
        self.assertEqual(report['plans'],[])
        self.assertIn('not that the repeated game has no equilibrium',' '.join(report['limitations']))

    def test_small_games_against_direct_bellman_deviations(self):
        # Direct target/punishment Bellman values, no linear-slack formula.
        discounts=(F(0),F(1,4),F(1,2),F(3,4),F(9,10))
        alarms=dict(RR=F(1,5),RX=F(3,4),XR=F(2,3),XX=1)
        for entries in product((-1,1),repeat=8):
            game={p:entries[2*j:2*j+2] for j,p in enumerate(PROFILES)}
            report=solve_public_signal_policy_game(game,alarm_probabilities=alarms)
            for p in report['plans']:
                target,punishment=p['target'],p['punishment']
                for delta in discounts:
                    feasible=[]
                    for i,c in enumerate(p['owner_incentive_constraints']):
                        vp=F(game[punishment][i])/(1-delta)
                        vt=(game[target][i]+delta*alarms[target]*vp)/(1-delta*(1-alarms[target]))
                        deviation=c['deviation_profile']
                        vd=game[deviation][i]+delta*((1-alarms[deviation])*vt+alarms[deviation]*vp)
                        feasible.append(vt>=vd)
                        self.assertEqual(contains(c['discount_interval'],delta),vt>=vd)
                    self.assertEqual(contains(p['common_discount_interval'],delta),all(feasible))

    def test_owner_specific_positive_affine_invariance(self):
        game=dict(RR=(3,2),RX=(0,1),XR=(5,0),XX=(2,4))
        other={p:(F(2,3)*x-9,F(5,7)*y+15) for p,(x,y) in game.items()}
        alarms=dict(RR=F(1,10),RX=F(4,5),XR=F(3,4),XX=F(1,2))
        a,b=(solve_public_signal_policy_game(g,alarm_probabilities=alarms) for g in (game,other))
        for p,q in zip(a['plans'],b['plans']):
            self.assertEqual(p['common_discount_interval'],q['common_discount_interval'])
            self.assertEqual([c['discount_interval'] for c in p['owner_incentive_constraints']],
                             [c['discount_interval'] for c in q['owner_incentive_constraints']])

    def test_bridge_preserves_original_continuation_and_resident_differences(self):
        args=dict(admission_slots=(1,1),extraction_gains=(3,3))
        people=residents()
        report=evaluate_bilateral_public_signal_competition(people,
            alarm_probabilities={p:F(1,5) for p in PROFILES},**args)
        self.assertEqual(report['continuation'],evaluate_bilateral_competition(people,**args))
        outcomes=report['continuation']['outcomes']
        for p,changes in zip(report['public_signal_game']['plans'],report['plan_resident_target_minus_punishment_stage_utilities']):
            self.assertEqual(changes,{r['id']:str(F(outcomes[p['target']]['resident_net_utilities'][r['id']])-
                F(outcomes[p['punishment']]['resident_net_utilities'][r['id']])) for r in people})
        self.assertTrue(report['resident_state_resets_each_period'])
        self.assertFalse(report['monitoring_estimated'])

    def test_input_order_digest_and_no_mutation(self):
        game=copy.deepcopy(PD)
        alarms=dict(RR=0,RX=F(1,2),XR=F(3,4),XX=1)
        originals=copy.deepcopy((game,alarms))
        a=solve_public_signal_policy_game(game,alarm_probabilities=alarms)
        b=solve_public_signal_policy_game(dict(reversed(list(game.items()))),
            alarm_probabilities=dict(reversed(list(alarms.items()))))
        self.assertEqual(a,b)
        self.assertEqual((game,alarms),originals)
        self.assertNotEqual(a['input_sha256'],solve_public_signal_policy_game(game,
            alarm_probabilities=dict(alarms,RR=F(1,10)))['input_sha256'])

    def test_bad_mappings_rows_and_probabilities_fail_closed(self):
        alarms={p:0 for p in PROFILES}
        for bad in (None,[],{},dict(alarms,extra=0),dict(RR=0,RX=0,XR=0)):
            with self.assertRaises(ValueError): solve_public_signal_policy_game(PD,alarm_probabilities=bad)
            with self.assertRaises(ValueError): solve_public_signal_policy_game(bad,alarm_probabilities=alarms)
        for bad in (None,True,0.1,'1/2',-1,F(3,2),object()):
            with self.assertRaises(ValueError): solve_public_signal_policy_game(PD,alarm_probabilities=dict(alarms,RR=bad))
        for bad in (None,'00',(0,),(0,0,0),(True,0),(0.1,0),('1/2',0)):
            with self.assertRaises(ValueError): solve_public_signal_policy_game(dict(PD,RR=bad),alarm_probabilities=alarms)

    def test_bit_budgets_cover_inputs_differences_products_and_roots(self):
        zero={p:(0,0) for p in PROFILES}
        alarms={p:0 for p in PROFILES}
        with self.assertRaises(ValueError): solve_public_signal_policy_game(dict(zero,RR=(1<<8192,0)),alarm_probabilities=alarms)
        with self.assertRaises(ValueError): solve_public_signal_policy_game(zero,alarm_probabilities=dict(alarms,RR=F(1,1<<8192)))
        with self.assertRaises(ValueError): solve_public_signal_policy_game(dict(zero,RR=(-(1<<8191),0),XR=(1<<8191,0)),alarm_probabilities=alarms)
        # A small probability times a large payoff can exceed the rational budget.
        with self.assertRaises(ValueError): solve_public_signal_policy_game(dict(zero,RR=((1<<8191)-1,0)),
            alarm_probabilities=dict(alarms,XR=F(1,(1<<8191)-3)))
        # Individually bounded differences can produce an oversized interval root.
        a,b=(1<<5000)-1,(1<<5000)-3
        with self.assertRaises(ValueError): solve_public_signal_policy_game(dict(RR=(0,0),RX=(0,0),XR=(-a,0),XX=(F(1,b),0)),
            alarm_probabilities=dict(RR=1,RX=0,XR=0,XX=0))


if __name__=='__main__': unittest.main()
