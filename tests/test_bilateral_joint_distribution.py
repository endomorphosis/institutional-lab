from collections import defaultdict
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest

from institutional_lab.bilateral_joint_distribution import (
    analyze_bilateral_joint_distribution as analyze, _forward_distribution, _product)
from institutional_lab.bilateral_joint_residents import solve_bilateral_joint_residents as solve
from validation.bilateral_joint_residents.run_checks import residents, evaluate as equilibria
from validation.bilateral_joint_distribution.run_checks import evaluate, dependence_examples


def enumerate_paths(solution):
    """Independent path replay: rebuild allocation/payoffs, not forward edge accounts."""
    nodes = {n['id']: n for n in solution['nodes']}
    inputs = solution['inputs']
    people = sorted(inputs['residents'], key=lambda r: r['id'])
    horizon = inputs['horizon']
    terminal, state_mass = defaultdict(F), defaultdict(F)
    totals = {k: [F(0), F(0)] for k in ('applications', 'admissions', 'rejections',
        'moving_costs', 'resident_net_utilities', 'resident_discounted_values', 'owner_payoffs')}

    def visit(key, probability):
        node = nodes[key]
        state_mass[key] += probability
        if not node['remaining_periods']:
            terminal[(tuple(node['jurisdictions']), tuple(map(F, node['liquid_resources'])))] += probability
            return
        elapsed = horizon-node['remaining_periods']
        p, q = map(F, node['owner_equilibrium']['second_action_probabilities'])
        for policy, owner_weight in zip(('RR','RX','XR','XX'), ((1-p)*(1-q),(1-p)*q,p*(1-q),p*q)):
            outcome = node['outcomes'][policy]
            a, b = map(F, outcome['resident_equilibrium']['second_action_probabilities'])
            for application, resident_weight in zip(('SS','SA','AS','AA'), ((1-a)*(1-b),(1-a)*b,a*(1-b),a*b)):
                weight = probability*owner_weight*resident_weight
                if not weight:
                    continue
                current = node['jurisdictions']
                admitted = set()
                for destination in (0, 1):
                    queue = sorted((i for i in (0,1) if application[i]=='A' and current[i]!=destination),
                                   key=lambda i: people[i]['priority'])
                    admitted.update(queue[:inputs['admission_slots'][destination]])
                after = tuple(1-current[i] if i in admitted else current[i] for i in (0,1))
                costs = tuple(F(people[i]['moving_cost']) if i in admitted else F(0) for i in (0,1))
                balances = tuple(F(node['liquid_resources'][i])-costs[i] for i in (0,1))
                successor = next(n for n in nodes.values() if n['remaining_periods']==node['remaining_periods']-1
                    and tuple(n['jurisdictions'])==after and tuple(map(F,n['liquid_resources']))==balances)
                for i in (0,1):
                    utility = F(people[i]['utility'][after[i]][policy[after[i]]=='X'])-costs[i]
                    receipts = sum(F(people[j]['owner_net_receipts'][i]) for j in (0,1) if after[j]==i)
                    owner_payoff = F(inputs['exposures'][i])*(receipts+(F(inputs['extraction_gains'][i]) if policy[i]=='X' else 0))
                    if policy[i]=='X':owner_payoff += F(inputs['policy_biases'][i])
                    values = dict(applications=int(application[i]=='A'), admissions=int(i in admitted),
                        rejections=int(application[i]=='A' and i not in admitted), moving_costs=costs[i],
                        resident_net_utilities=utility,
                        resident_discounted_values=F(inputs['resident_discount'])**elapsed*utility,
                        owner_payoffs=F(inputs['owner_discounts'][i])**elapsed*owner_payoff)
                    for name,value in values.items():totals[name][i] += weight*value
                visit(successor['id'],weight)

    visit(solution['root'],F(1))
    return terminal,state_mass,totals


class JointDistributionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.solutions = equilibria()['scenarios']
        cls.reports = {name:_forward_distribution(s) for name,s in cls.solutions.items()}

    def test_all_retained_scenarios_against_independent_path_replay(self):
        for name,solution in self.solutions.items():
            with self.subTest(name=name):self.check_replay(solution,self.reports[name])

    def check_replay(self, solution, report):
        terminal,state_mass,totals = enumerate_paths(solution)
        actual = {(tuple(row['jurisdictions']),tuple(map(F,row['liquid_resources']))):F(row['probability'])
                  for row in report['terminal_states']}
        self.assertEqual(actual,terminal)
        self.assertEqual(sum(actual.values()),1)
        for row in report['state_probabilities']:
            self.assertEqual(F(row['probability']),state_mass[row['state']])
        for name in totals:self.assertEqual(list(map(F,report['expected_accounts'][name])),totals[name])
        self.assertTrue(all(report['reconciliation'].values()))
        for t in range(report['horizon']+1):
            self.assertEqual(sum(F(row['probability']) for row in report['state_probabilities'] if row['elapsed_period']==t),1)
        self.assertEqual(report['reachable_state_count'],sum(value>0 for value in state_mass.values()))
        for period in report['periods']:
            self.assertEqual(sum(F(edge['probability']) for edge in period['edges']),1)
            self.assertTrue(all(F(edge['probability'])>0 for edge in period['edges']))
        means = [sum(p*locations[i] for (locations,funds),p in terminal.items()) for i in (0,1)]
        self.assertEqual(F(report['terminal_jurisdiction_one_covariance']),
            sum(p*locations[0]*locations[1] for (locations,funds),p in terminal.items())-means[0]*means[1])
        initial = [F(r['liquid_resources']) for r in sorted(solution['inputs']['residents'],key=lambda r:r['id'])]
        spending = [(p,tuple(initial[i]-funds[i] for i in (0,1))) for (locations,funds),p in terminal.items()]
        expenses = [sum(p*spent[i] for p,spent in spending) for i in (0,1)]
        self.assertEqual(F(report['moving_expenditure_covariance']),
            sum(p*spent[0]*spent[1] for p,spent in spending)-expenses[0]*expenses[1])
        self.assertEqual(list(map(F,report['moving_expenditure_variances'])),
            [sum(p*(spent[i]-expenses[i])**2 for p,spent in spending) for i in (0,1)])
        self.assertEqual(sum(map(F,report['terminal_affordability_probabilities'].values())),1)

    def test_shared_policy_mixing_does_not_imply_independent_residents(self):
        report = self.reports['mixed_owners_scarce']
        self.assertEqual(report['terminal_location_probabilities'],{'00':'5/56','01':'0','10':'0','11':'51/56'})
        self.assertEqual(report['terminal_jurisdiction_one_marginals'],['51/56','51/56'])
        self.assertEqual(report['terminal_same_jurisdiction_probability'],'1')
        self.assertEqual(report['terminal_jurisdiction_one_covariance'],'255/3136')
        self.assertNotEqual(F(report['terminal_location_probabilities']['11']),F(51,56)**2)
        self.assertEqual(report['moving_expenditure_variances'],['255/3136','0'])

    def test_negative_location_and_positive_expenditure_dependence(self):
        cases={}
        for name,(people,args) in dependence_examples().items():
            solution=solve(people,**args);report=_forward_distribution(solution)
            self.check_replay(solution,report);cases[name]=report
        negative=cases['negative_location_dependence']
        self.assertEqual(negative['terminal_location_probabilities'],{'00':'1/3','01':'2/5','10':'4/15','11':'0'})
        self.assertEqual(negative['terminal_jurisdiction_one_covariance'],'-8/75')
        spending=cases['correlated_moving_expenditure']
        self.assertEqual(spending['moving_expenditure_covariance'],'53/1280')
        self.assertEqual(spending['terminal_jurisdiction_one_covariance'],'39/6400')
        # A return leaves the same location with less cash; location-only merging would erase this risk.
        self.assertEqual([(row['liquid_resources'],row['probability']) for row in spending['terminal_states']
            if row['jurisdictions']==[0,0]],[(['3','3'],'19/20'),(['3','1'],'1/40')])

    def test_reachable_conditional_resident_mixing(self):
        people,args=dependence_examples()['reachable_resident_mixing']
        solution=solve(people,**args);report=_forward_distribution(solution)
        self.check_replay(solution,report)
        root=solution['nodes'][0]
        self.assertEqual(root['owner_equilibrium']['selected_pure_profile'],'XR')
        self.assertEqual(root['outcomes']['XR']['resident_equilibrium']['pure_nash_profiles'],[])
        edges=report['periods'][0]['edges']
        self.assertEqual([(e['policy'],e['application'],e['probability']) for e in edges],
            [('XR',a,'1/4') for a in ('SS','SA','AS','AA')])
        self.assertEqual(report['expected_accounts']['resident_discounted_values'],['9/2','10'])
        self.assertEqual(report['expected_accounts']['owner_payoffs'],['1/4','0'])
        self.assertEqual(report['expected_accounts']['moving_costs'],['1','1'])
        self.assertEqual(report['terminal_location_probabilities'],{'00':'1/2','01':'0','10':'1/2','11':'0'})

    def test_zero_horizon_and_zero_cost_affordability(self):
        report = analyze([dict(r,moving_cost=0,liquid_resources=0) for r in residents()],
            horizon=0,admission_slots=(0,0),extraction_gains=(0,0))
        self.assertEqual(report['periods'],[])
        self.assertEqual(report['reachable_state_count'],1)
        self.assertEqual(report['terminal_affordability_probabilities'],{'00':'0','01':'0','10':'0','11':'1'})
        for value in report['expected_accounts'].values():self.assertEqual(value,['0','0'])
        for value in report['moving_expenditure_variances']:self.assertEqual(value,'0')

    def test_identity_order_and_affordability_not_permission(self):
        people = [dict(r,priority=1-i,liquid_resources=1) for i,r in enumerate(residents())]
        args = dict(horizon=1,admission_slots=(1,1),extraction_gains=(1,1))
        report = analyze(people,**args)
        self.assertEqual(report,analyze(list(reversed(people)),**args))
        self.assertEqual(report['resident_order'],['a','b'])
        self.assertEqual(report['terminal_affordability_probabilities'],{'00':'0','01':'0','10':'1','11':'0'})
        blocked = analyze([dict(r,departure_allowed=False) for r in people],**args)
        self.assertEqual(blocked['terminal_affordability_probabilities']['11'],'1')
        self.assertEqual(blocked['expected_accounts']['admissions'],['0','0'])

    def test_rejected_applications_remain_distinct_after_paths_merge(self):
        report = self.reports['rejected_application_tie']
        self.assertEqual(report['expected_accounts']['applications'],['1','1'])
        self.assertEqual(report['expected_accounts']['admissions'],['1','0'])
        self.assertEqual(report['expected_accounts']['rejections'],['0','1'])
        self.assertEqual(report['expected_accounts']['moving_costs'],['1','0'])
        self.assertTrue(any(F(row['probability'])==0 for row in report['state_probabilities']))

    def test_bounded_randomized_exact_path_replay(self):
        rng = random.Random(39147)
        for case in range(48):
            people = residents(3)
            for r in people:
                utility=[]
                for _ in (0,1):
                    x=rng.randrange(-2,5);utility.append((x,x-rng.randrange(4)))
                r.update(origin=rng.randrange(2),utility=utility,moving_cost=rng.randrange(3),
                    owner_net_receipts=(rng.randrange(-3,5),rng.randrange(-3,5)),
                    departure_allowed=bool(rng.randrange(2)),admissible=bool(rng.randrange(2)))
            args = dict(horizon=case%5,admission_slots=(rng.randrange(3),rng.randrange(3)),
                extraction_gains=(rng.randrange(4),rng.randrange(4)),exposures=(F(1,2),1),
                policy_biases=(-1,1),owner_discounts=(F(1,2),0),resident_discount=F(2,3))
            with self.subTest(case=case):
                solution=solve(people,**args);self.check_replay(solution,_forward_distribution(solution))

    def test_input_validation_immutability_and_arithmetic_limit(self):
        people = residents();original=deepcopy(people);rng_state=random.getstate()
        args=dict(horizon=2,admission_slots=(1,1),extraction_gains=(1,1))
        report=analyze(people,**args)
        self.assertEqual(people,original);self.assertEqual(random.getstate(),rng_state)
        self.assertEqual(report,analyze(people,**args))
        for bad in (True,5,-1,1.0):
            with self.assertRaises(ValueError):analyze(people,**dict(args,horizon=bad))
        with self.assertRaises(ValueError):analyze([people[0]],**args)
        with self.assertRaises(ValueError):analyze(people,**dict(args,resident_discount=0.5))
        with self.assertRaises(ValueError):_product(F(2**8191),F(2))
        self.assertFalse(report['empirical_data_used'])
        self.assertFalse(report['complete_dynamic_equilibrium_set'])
        self.assertFalse(report['whole_society_validated'])

    def test_saved_report_cli_and_output_guards(self):
        expected=evaluate()
        saved=Path('validation/bilateral_joint_distribution/examples.json')
        self.assertEqual(json.loads(saved.read_text()),expected)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'report.json'
            command=[sys.executable,'-m','validation.bilateral_joint_distribution.run_checks','--output',str(path)]
            result=subprocess.run(command,capture_output=True,text=True)
            self.assertEqual(result.returncode,0,result.stderr)
            self.assertEqual(json.loads(path.read_text()),expected)
            self.assertNotEqual(subprocess.run(command,capture_output=True).returncode,0)
            for protected in ('empirical/_joint_distribution_forbidden.json','history/_joint_distribution_forbidden.json'):
                result=subprocess.run(command[:-1]+[protected],capture_output=True)
                self.assertNotEqual(result.returncode,0)
                self.assertFalse(Path(protected).exists())


if __name__ == '__main__':
    unittest.main()
