import json
import math
import unittest
from fractions import Fraction as Q

from institutional_lab.fairness import (
    Parameters, payoff_matrix, effective_payoff_matrix, invasion_advantage,
    fairness_invasion_threshold, pure_ess, analytic_report, finite_payoffs,
    transition_probabilities, exact_fixation_probability, simulate_invasion,
    invasion_trials, json_ready, full_payoff_matrix, population_payoffs,
    simulate_population, experiment_suite,
)


class FairnessTests(unittest.TestCase):
    def test_default_exact_matrix(self):
        self.assertEqual(payoff_matrix(Parameters()),
            ((Q(1), Q(23,20), Q(-1,2)),
             (Q(17,20), Q(19,10), Q(-1,5)),
             (Q(3,2), Q(3,10), Q(0))))

    def test_float_input_uses_decimal_not_binary_fraction(self):
        self.assertEqual(Parameters(monitoring=0.1).monitoring, Q(1,10))

    def test_invalid_parameters(self):
        for kwargs in ({'benefit':1}, {'cost':0}, {'same_tag':-0.1},
                       {'leakage':1.1}, {'monitoring':-1}, {'assortment':2},
                       {'benefit':float('inf')}, {'leakage':float('nan')},
                       {'benefit':True}, {'monitoring':'nonsense'}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                Parameters(**kwargs)

    def test_invasion_threshold_grid_exact(self):
        for s in (Q(0), Q(1,2), Q(1)):
            for a in (Q(0), Q(1,5), Q(1)):
                for l in (Q(0), Q(1,10), Q(1)):
                    p = Parameters(same_tag=s, assortment=a, leakage=l)
                    self.assertEqual(invasion_advantage(p,'F','E'),
                                     fairness_invasion_threshold(p))

    def test_fairness_emergence_and_establishment_differ(self):
        p = Parameters()
        self.assertEqual(invasion_advantage(p,'F','E'), Q(-3,20))
        self.assertTrue(pure_ess(effective_payoff_matrix(p), 'F')['strict'])
        self.assertGreater(invasion_advantage(p,'D','E'), 0)
        self.assertFalse(pure_ess(effective_payoff_matrix(p), 'E')['ess'])

    def test_assortment_success_example(self):
        p = Parameters(assortment='1/5')
        B = effective_payoff_matrix(p)
        self.assertEqual(B[1][0], Q(53,50))
        self.assertEqual(B[0][1], Q(28,25))
        self.assertEqual(B[2][1], Q(6,25))
        self.assertTrue(pure_ess(B, 'F')['ess'])

    def test_expensive_monitoring_fails(self):
        p = Parameters(monitoring=3)
        self.assertFalse(pure_ess(effective_payoff_matrix(p),'F')['ess'])
        self.assertLess(invasion_advantage(p,'F','E'),0)

    def test_single_tie_second_condition(self):
        A = ((0,0,0),(1,0,1),(0,-1,0))
        result = pure_ess(A,'F')
        self.assertTrue(result['ess'])
        self.assertFalse(result['strict'])
        self.assertEqual(result['tie_minimum'],1)

    def test_mixed_tie_can_fail_despite_pure_tie_checks(self):
        A = ((0,0,4),(1,0,1),(4,0,0))
        result = pure_ess(A,'F')
        self.assertFalse(result['ess'])
        self.assertEqual(result['tie_minimum'],-1)

    def test_mixed_tie_zero_is_not_ess(self):
        A = ((0,0,2),(1,0,1),(2,0,0))
        self.assertEqual(pure_ess(A,'F')['tie_minimum'],0)
        self.assertFalse(pure_ess(A,'F')['ess'])

    def test_mixed_tie_strict_second_condition(self):
        A = ((0,0,1),(1,0,1),(1,0,0))
        self.assertEqual(pure_ess(A,'F')['tie_minimum'],Q(1,2))
        self.assertTrue(pure_ess(A,'F')['ess'])

    def test_bad_matrix_and_strategy(self):
        with self.assertRaises(ValueError):
            pure_ess(((1,2),(3,4)),'F')
        with self.assertRaises(ValueError):
            invasion_advantage(Parameters(),'X','E')

    def test_singleton_gets_no_fictitious_partner(self):
        p = Parameters(assortment=1)
        A = payoff_matrix(p)
        mi, re = finite_payoffs(p,10,1,'F','E')
        self.assertEqual(mi,A[1][0])
        self.assertEqual(re,(A[0][1]+8*A[0][0])/9)
        self.assertNotEqual(mi,effective_payoff_matrix(p)[1][0])

    def test_two_agents_always_actual_other(self):
        p = Parameters(assortment=1)
        self.assertEqual(finite_payoffs(p,2,1,'F','E'),
                         (payoff_matrix(p)[1][0],payoff_matrix(p)[0][1]))

    def test_cluster_can_use_assortment(self):
        p = Parameters(assortment=1)
        self.assertEqual(finite_payoffs(p,10,2,'F','E'),(Q(19,10),Q(1)))

    def test_self_exclusion_random(self):
        p = Parameters()
        mi, re = finite_payoffs(p,10,2,'F','E')
        A=payoff_matrix(p)
        self.assertEqual(mi,(A[1][1]+8*A[1][0])/9)
        self.assertEqual(re,(2*A[0][1]+7*A[0][0])/9)

    def test_transition_probability_and_odds(self):
        p=Parameters(assortment='1/5')
        for count in range(1,20):
            up,down,stay=transition_probabilities(p,20,count,'F','E',2)
            mi,re=finite_payoffs(p,20,count,'F','E')
            self.assertAlmostEqual(up+down+stay,1)
            self.assertTrue(all(0<=x<=1 for x in (up,down,stay)))
            self.assertAlmostEqual(math.log(up/down),2*float(mi-re))

    def test_neutral_exact_fixation(self):
        p=Parameters(assortment=1,monitoring=40)
        for n in (2,10,50):
            for initial in (1,n-1):
                self.assertAlmostEqual(exact_fixation_probability(p,n,initial,'F','D',0),initial/n)

    def test_reverse_fixation_symmetry_two_agents(self):
        p=Parameters()
        forward=exact_fixation_probability(p,2,1,'F','D')
        reverse=exact_fixation_probability(p,2,1,'D','F')
        self.assertAlmostEqual(forward+reverse,1)

    def test_extreme_selection_stays_finite(self):
        for m,r in (('F','D'),('D','F')):
            prob=exact_fixation_probability(Parameters(),50,1,m,r,10000)
            self.assertTrue(math.isfinite(prob) and 0<=prob<=1)

    def test_huge_payoffs_rejected_but_neutral_still_exact(self):
        p=Parameters(benefit=10**500)
        with self.assertRaises(ValueError):
            transition_probabilities(p,10,1,'F','E')
        self.assertAlmostEqual(exact_fixation_probability(p,10,1,'F','E',0),.1)

    def test_cumulative_fixation_overflow_rejected(self):
        p=Parameters(benefit=2,cost=1,same_tag=0,monitoring=0,leakage=1)
        with self.assertRaises(ValueError):
            exact_fixation_probability(p,100,1,'F','E',1e307)

    def test_no_updates_is_censored_not_extinct(self):
        result=simulate_invasion(Parameters(),max_updates=0)
        self.assertEqual(result['outcome'],'censored')
        self.assertEqual(result['final_mutants'],1)
        self.assertEqual(result['updates'],0)

    def test_repeatable(self):
        kw=dict(population=20,initial_mutants=2,seed=1234,mutant='F',resident='E')
        self.assertEqual(simulate_invasion(Parameters(),**kw),simulate_invasion(Parameters(),**kw))
        self.assertEqual(invasion_trials(Parameters(),trials=10,**kw),invasion_trials(Parameters(),trials=10,**kw))

    def test_censor_bounds_not_discarded(self):
        report=invasion_trials(Parameters(),trials=10,max_updates=0)
        self.assertEqual(report['counts'],{'fixation':0,'extinction':0,'censored':10})
        self.assertEqual(report['eventual_fixation_empirical_bounds'],[0,1])
        self.assertEqual(report['observed_fixation_fraction'],0)

    def test_neutral_monte_carlo_agrees_with_chain(self):
        report=invasion_trials(Parameters(),trials=1000,population=10,
                               initial_mutants=2,beta=0,seed=871,max_updates=100000)
        self.assertEqual(report['counts']['censored'],0)
        self.assertLess(abs(report['observed_fixation_fraction']-.2),.05)
        self.assertEqual(sum(report['counts'].values()),1000)

    def test_selected_monte_carlo_agrees_with_chain(self):
        report=invasion_trials(Parameters(assortment='1/5'),trials=600,population=20,
                               initial_mutants=2,beta=1,seed=551,max_updates=100000)
        self.assertEqual(report['counts']['censored'],0)
        self.assertLess(abs(report['observed_fixation_fraction']-report['chain_eventual_fixation']),.06)

    def test_all_ordered_pairs_can_run(self):
        for m in ('E','F','D'):
            for r in ('E','F','D'):
                if m!=r:
                    result=simulate_invasion(Parameters(),population=10,mutant=m,resident=r,seed=4)
                    self.assertIn(result['outcome'],('fixation','extinction','censored'))

    def test_invalid_simulation_inputs(self):
        for kw in ({'population':1},{'initial_mutants':0},{'initial_mutants':50},
                   {'population':True},{'max_updates':-1},{'seed':-1},
                   {'beta':-1},{'beta':float('nan')},{'beta':True},
                   {'mutant':'F','resident':'F'}):
            with self.subTest(kw=kw),self.assertRaises(ValueError):
                simulate_invasion(Parameters(),**kw)

    def test_unconditional_robustness_challenger(self):
        for a in (0, Q(1,5), 1):
            p=Parameters(assortment=a)
            self.assertEqual(invasion_advantage(p,'H','F'),p.monitoring)
            self.assertEqual(full_payoff_matrix(p)[3],(Q(1,2),Q(2),Q(-1),Q(2)))
            mi,re=finite_payoffs(p,50,1,'H','F')
            self.assertEqual(mi-re,p.monitoring)
            self.assertGreater(exact_fixation_probability(p,50,1,'H','F'),1/50)

    def test_unconditional_zero_cost_neutrality(self):
        p=Parameters(monitoring=0,assortment='1/5')
        self.assertEqual(invasion_advantage(p,'H','F'),0)
        self.assertAlmostEqual(exact_fixation_probability(p,50,1,'H','F'),1/50)

    def test_multitype_kernel_agrees_with_pair_kernel(self):
        p=Parameters(assortment='1/5')
        for count in (1,2,10,19):
            mi,re=finite_payoffs(p,20,count,'H','F')
            pay=population_payoffs(p,(0,20-count,0,count))
            self.assertEqual(pay[3],mi)
            self.assertEqual(pay[1],re)
            self.assertIsNone(pay[0])

    def test_common_singleton_fallback(self):
        p=Parameters(assortment=1)
        self.assertEqual(population_payoffs(p,(10,1,10,10)),
                         population_payoffs(Parameters(),(10,1,10,10)))

    def test_population_reproducible_conserved(self):
        kw=dict(counts=(4,4,4,4),seed=771,max_updates=10000)
        result=simulate_population(Parameters(),**kw)
        self.assertEqual(result,simulate_population(Parameters(),**kw))
        self.assertEqual(sum(result['final_counts'].values()),16)
        self.assertTrue(all(x>=0 for x in result['final_counts'].values()))
        self.assertLessEqual(result['updates'],10000)

    def test_population_monomorphic_and_censor(self):
        self.assertEqual(simulate_population(Parameters(),counts=(0,10,0,0))['outcome'],'F')
        self.assertEqual(simulate_population(Parameters(),counts=(2,2,2,2),max_updates=0)['outcome'],'censored')

    def test_population_bad_counts(self):
        for counts in ((1,2,3),(1,-1,2,3),(True,2,3,4),(0,0,0,0)):
            with self.assertRaises(ValueError):
                simulate_population(Parameters(),counts=counts)

    def test_suite_smoke_and_censor_retention(self):
        report=experiment_suite(replicates=2,population=8,max_steps=0,seed=11)
        self.assertEqual(len(report['scenarios']),3)
        for scenario in report['scenarios']:
            self.assertEqual(len(scenario['pairwise_trials']),16)
            for pair in scenario['pairwise_trials']:
                self.assertEqual(pair['counts']['censored'],2)
            for multi in scenario['multitype_trials']:
                self.assertEqual(multi['counts']['censored'],2)
        json.dumps(report,allow_nan=False)

    def test_report_json(self):
        report=json_ready(analytic_report(Parameters()))
        encoded=json.dumps(report,allow_nan=False)
        self.assertIn('17/20',encoded)


if __name__=='__main__':
    unittest.main()
