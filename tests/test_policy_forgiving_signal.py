import copy
from fractions import Fraction as F
from itertools import product
import unittest

from institutional_lab.bilateral_policy_competition import evaluate_bilateral_competition
from institutional_lab.policy_public_signal import solve_public_signal_policy_game
from institutional_lab.policy_forgiving_signal import (
    solve_forgiving_signal_policy_game, evaluate_bilateral_forgiving_signal_competition)
from validation.bilateral_policy_competition.run_checks import residents

PROFILES = ('RR','RX','XR','XX')
PD = dict(RR=(3,3), RX=(0,5), XR=(5,0), XX=(1,1))
UNIT = dict(lower='0',upper='1',lower_closed=True,upper_closed=False)
ALARMS = dict(RR=F(4,5),RX=F(4,5),XR=F(4,5),XX=F(1,10))


def solve(game=PD, alarms=ALARMS, recovery=F(1,5)):
    return solve_forgiving_signal_policy_game(game,alarm_probabilities=alarms,
                                            recovery_probability=recovery)


def plan(report,target,punishment):
    return next(p for p in report['plans'] if (p['target'],p['punishment'])==(target,punishment))


def contains(interval,delta):
    if interval is None: return False
    lo,hi=F(interval['lower']),F(interval['upper'])
    return lo<=delta<=hi and (delta!=hi or interval['upper_closed'])


class ForgivingSignalTests(unittest.TestCase):
    def test_zero_recovery_matches_absorbing_solver(self):
        for game in (PD,dict(RR=(3,2),RX=(0,1),XR=(5,0),XX=(2,4)),
                     {p:(0,0) for p in PROFILES}):
            old=solve_public_signal_policy_game(game,alarm_probabilities=ALARMS)
            new=solve(game,recovery=0)
            self.assertEqual(old['pure_nash_punishment_profiles'],new['pure_nash_punishment_profiles'])
            for p,q in zip(old['plans'],new['plans']):
                for key in ('target','punishment','owner_incentive_constraints',
                            'common_discount_interval','sustainable_for_some_discount_pair',
                            'sustainable_for_some_common_discount'):
                    self.assertEqual(p[key],q[key])

    def test_forgiveness_weakens_deterrence_in_pd(self):
        alarms=dict(RR=0,RX=1,XR=1,XX=1)
        for k,threshold in ((0,'1/2'),(F(1,3),'3/5'),(1,None)):
            domain=plan(solve(PD,alarms,k),'RR','XX')['common_discount_interval']
            if threshold is None: self.assertIsNone(domain)
            else: self.assertEqual(domain,dict(UNIT,lower=threshold))

    def test_competition_recurrence_and_separate_resident_averages(self):
        for k,threshold,share,mean,resident_mean in ((0,'1/3','0',None,'4'),
                (F(1,5),'5/14','2/3','5','4/3'),(1,'1/2','10/11','1','4/11')):
            report=evaluate_bilateral_forgiving_signal_competition(residents(4),
                admission_slots=(1,1),extraction_gains=(3,3),alarm_probabilities=ALARMS,
                recovery_probability=k)
            p=plan(report['forgiving_signal_game'],'XX','RR')
            self.assertEqual(p['common_discount_interval'],dict(UNIT,lower=threshold))
            state=p['state_accounting_under_obedience']
            self.assertEqual(state['long_run_episode_shares_from_initial_target']['target'],share)
            self.assertEqual(state['target_spell']['expected_episodes_including_entry'],'10')
            self.assertEqual(state['punishment_spell_conditional_on_entry']['expected_episodes_including_entry'],mean)
            account=next(a for a in report['plan_resident_accounts'] if a['target']=='XX' and a['punishment']=='RR')
            self.assertEqual(account['target_minus_punishment_stage_utilities'],dict(resident_0='-4',resident_1='-4'))
            self.assertEqual(account['long_run_mean_episode_utilities_under_obedience'],
                             dict(resident_0=resident_mean,resident_1=resident_mean))

    def test_recovery_cannot_make_non_nash_punishment_credible(self):
        for k in (0,F(1,2),1):
            report=solve(recovery=k)
            self.assertEqual(report['pure_nash_punishment_profiles'],['XX'])
            self.assertTrue(all(p['punishment']=='XX' for p in report['plans']))
        matching=dict(RR=(1,-1),RX=(-1,1),XR=(-1,1),XX=(1,-1))
        self.assertEqual(solve(matching)['plans'],[])

    def test_uninformative_alarm_supports_only_stage_nash_target(self):
        for q,k in product((0,F(1,3),1),repeat=2):
            report=solve(alarms={p:q for p in PROFILES},recovery=k)
            for p in report['plans']:
                self.assertEqual(p['common_discount_interval'],UNIT if p['target']=='XX' else None)

    def test_upper_bound_singleton_and_heterogeneous_domains(self):
        alarms=dict(RR=0,RX=F(1,2),XR=F(1,2),XX=0)
        p=plan(solve(dict(RR=(2,2),RX=(0,1),XR=(1,0),XX=(4,4)),alarms,F(1,2)),'RR','XX')
        self.assertEqual(p['common_discount_interval'],dict(UNIT,upper='2/3',upper_closed=True))
        p=plan(solve(dict(RR=(0,0),RX=(0,0),XR=(0,0),XX=(1,1)),alarms,F(1,2)),'RR','XX')
        self.assertEqual(p['common_discount_interval'],dict(UNIT,upper='0',upper_closed=True))
        p=plan(solve(dict(RR=(3,2),RX=(0,1),XR=(5,0),XX=(2,4)),
                     dict(RR=0,RX=1,XR=1,XX=1),F(1,3)),'RR','XX')
        self.assertTrue(p['sustainable_for_some_discount_pair'])
        self.assertIsNone(p['common_discount_interval'])

    def test_all_indifference_and_equal_state_actions(self):
        report=solve({p:(0,0) for p in PROFILES})
        self.assertEqual(len(report['plans']),16)
        self.assertTrue(all(p['common_discount_interval']==UNIT for p in report['plans']))
        p=plan(report,'RR','RR')
        self.assertTrue(p['state_accounting_under_obedience']['both_states_recur_almost_surely'])

    def test_all_rate_corners_and_stationary_balances(self):
        for q,k in product((0,F(1,3),1),repeat=2):
            report=solve(alarms={p:q for p in PROFILES},recovery=k)
            for p in report['plans']:
                state=p['state_accounting_under_obedience']
                shares=state['long_run_episode_shares_from_initial_target']
                t,u=F(shares['target']),F(shares['punishment'])
                self.assertEqual(t+u,1)
                self.assertEqual(t*q,u*k)
                self.assertEqual(t,F(1) if q+k==0 else F(k)/(q+k))
                self.assertEqual(state['unique_stationary_distribution'],q+k>0)
                self.assertEqual(state['episode_distribution_converges_from_initial_target'],not(q==k==1))
                self.assertEqual(state['both_states_recur_almost_surely'],q>0 and k>0)
                self.assertEqual(state['second_eigenvalue'],str(F(1)-q-k))
                self.assertEqual(state['transition_matrix'],[[str(F(1)-q),str(F(q))],[str(F(k)),str(F(1)-k)]])
                for rate,spell in ((q,state['target_spell']),(k,state['punishment_spell_conditional_on_entry'])):
                    self.assertEqual(spell['expectation_is_infinite'],rate==0)
                    self.assertEqual(spell['expected_episodes_including_entry'],None if rate==0 else str(1/F(rate)))
                    self.assertEqual(spell['eventual_exit_probability'],str(int(rate>0)))

    def test_periodic_case_has_cesaro_not_distribution_limit(self):
        p=plan(solve(alarms={p:1 for p in PROFILES},recovery=1),'RR','XX')
        state=p['state_accounting_under_obedience']
        matrix=[[F(x) for x in row] for row in state['transition_matrix']]
        distribution=[F(1),F(0)]; counts=[F(0),F(0)]
        for _ in range(20):
            counts=[a+b for a,b in zip(counts,distribution)]
            distribution=[sum(distribution[i]*matrix[i][j] for i in (0,1)) for j in (0,1)]
        self.assertEqual(distribution,[1,0])
        self.assertEqual([x/20 for x in counts],[F(1,2),F(1,2)])
        self.assertFalse(state['episode_distribution_converges_from_initial_target'])

    def test_direct_two_state_bellman_deviations(self):
        alarms=dict(RR=F(1,5),RX=F(3,4),XR=F(2,3),XX=1)
        for entries in product((-1,1),repeat=8):
            game={p:entries[2*j:2*j+2] for j,p in enumerate(PROFILES)}
            for k in (F(0),F(1,3),F(1)):
                report=solve(game,alarms,k)
                for p in report['plans']:
                    t,pun=p['target'],p['punishment']; q=alarms[t]
                    for delta in (F(0),F(1,2),F(9,10)):
                        feasible=[]
                        # Cramer's rule for the full Bellman matrix, not slack formula.
                        a,b,c,d=1-delta*(1-q),-delta*q,-delta*k,1-delta*(1-k)
                        det=a*d-b*c
                        self.assertGreater(det,0)
                        for i,con in enumerate(p['owner_incentive_constraints']):
                            vt=(game[t][i]*d-b*game[pun][i])/det
                            vp=(a*game[pun][i]-c*game[t][i])/det
                            alt=con['deviation_profile']; r=alarms[alt]
                            vd=game[alt][i]+delta*((1-r)*vt+r*vp)
                            feasible.append(vt>=vd)
                            self.assertEqual(contains(con['discount_interval'],delta),vt>=vd)
                        self.assertEqual(contains(p['common_discount_interval'],delta),all(feasible))

    def test_positive_affine_owner_invariance(self):
        game=dict(RR=(3,2),RX=(0,1),XR=(5,0),XX=(2,4))
        changed={p:(F(2,3)*x-9,F(5,7)*y+15) for p,(x,y) in game.items()}
        a,b=solve(game),solve(changed)
        for p,q in zip(a['plans'],b['plans']):
            self.assertEqual(p['common_discount_interval'],q['common_discount_interval'])
            self.assertEqual([c['discount_interval'] for c in p['owner_incentive_constraints']],
                             [c['discount_interval'] for c in q['owner_incentive_constraints']])

    def test_bridge_preserves_continuation_and_per_resident_accounting(self):
        args=dict(admission_slots=(1,1),extraction_gains=(3,3))
        people=residents()
        report=evaluate_bilateral_forgiving_signal_competition(people,**args,
            alarm_probabilities=ALARMS,recovery_probability=F(1,5))
        self.assertEqual(report['continuation'],evaluate_bilateral_competition(people,**args))
        outcomes=report['continuation']['outcomes']
        for p,account in zip(report['forgiving_signal_game']['plans'],report['plan_resident_accounts']):
            self.assertEqual((p['target'],p['punishment']),(account['target'],account['punishment']))
            w=F(p['state_accounting_under_obedience']['long_run_episode_shares_from_initial_target']['target'])
            for person in people:
                key=person['id']; t=F(outcomes[p['target']]['resident_net_utilities'][key]); u=F(outcomes[p['punishment']]['resident_net_utilities'][key])
                self.assertEqual(account['target_minus_punishment_stage_utilities'][key],str(t-u))
                self.assertEqual(account['long_run_mean_episode_utilities_under_obedience'][key],str(w*t+(1-w)*u))
        for key in ('empirical_data_used','monitoring_estimated','recovery_estimated','whole_society_validated'):
            self.assertFalse(report[key])

    def test_digest_order_no_mutation_and_recovery_coverage(self):
        game,alarms=copy.deepcopy((PD,ALARMS)); original=copy.deepcopy((game,alarms))
        a=solve(game,alarms); b=solve(dict(reversed(list(game.items()))),dict(reversed(list(alarms.items()))))
        self.assertEqual(a,b); self.assertEqual((game,alarms),original)
        self.assertNotEqual(a['input_sha256'],solve(game,alarms,recovery=0)['input_sha256'])
        self.assertNotEqual(a['input_sha256'],solve(game,dict(alarms,RR=0))['input_sha256'])

    def test_invalid_inputs_fail_closed(self):
        for bad in (None,[],{},dict(ALARMS,extra=0),dict(RR=0,RX=0,XR=0)):
            with self.assertRaises(ValueError): solve(PD,bad)
            with self.assertRaises(ValueError): solve(bad,ALARMS)
        for bad in (None,True,0.1,'1/2',-1,F(3,2),object()):
            with self.assertRaises(ValueError): solve(recovery=bad)
            with self.assertRaises(ValueError): solve(alarms=dict(ALARMS,RR=bad))
        for bad in (None,'00',(0,),(0,0,0),(True,0),(0.1,0),('1/2',0)):
            with self.assertRaises(ValueError): solve(dict(PD,RR=bad))

    def test_bit_budgets_cover_inputs_rates_products_and_roots(self):
        zero={p:(0,0) for p in PROFILES}; alarms={p:0 for p in PROFILES}
        for kwargs in (dict(game=dict(zero,RR=(1<<8192,0))),
                       dict(recovery=F(1,1<<8192)),
                       dict(alarms=dict(alarms,RR=F(1,1<<8192)))):
            with self.assertRaises(ValueError): solve(**kwargs)
        with self.assertRaises(ValueError): solve(dict(zero,RR=(-(1<<8191),0),XR=(1<<8191,0)),alarms,0)
        with self.assertRaises(ValueError): solve(dict(zero,RR=((1<<8191)-1,0)),dict(alarms,XR=F(1,(1<<8191)-3)),0)
        a,b=(1<<5000)-1,(1<<5000)-3
        with self.assertRaises(ValueError): solve(zero,dict(alarms,RR=F(1,a)),F(1,b))
        with self.assertRaises(ValueError): solve(dict(RR=(0,0),RX=(0,0),XR=(-a,0),XX=(F(1,b),0)),dict(RR=1,RX=0,XR=0,XX=0),0)


if __name__=='__main__': unittest.main()
