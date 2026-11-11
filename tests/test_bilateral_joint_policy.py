from copy import deepcopy
from fractions import Fraction as F
import unittest

from institutional_lab.bilateral_joint_policy import solve_bilateral_joint_policy as solve, _bounded
from institutional_lab.bilateral_dynamic_policy import solve_bilateral_dynamic_policy as myopic
from validation.bilateral_resident_dynamics.run_checks import residents


class BilateralJointPolicyTests(unittest.TestCase):
    def run_game(self, people=None, **kwargs):
        args = dict(horizon=3, admission_slots=(1, 1), extraction_gains=(3, 3))
        args.update(kwargs)
        return solve(residents(2)[:1] if people is None else people, **args)

    def test_joint_migration_changes_owner_equilibrium(self):
        args=dict(horizon=2,admission_slots=(1,1),extraction_gains=(1,1))
        joint=self.run_game(**args)
        old=myopic(residents(2)[:1],**args)
        root=joint['nodes'][0]
        self.assertEqual(root['pure_nash_profiles'],['RX'])
        self.assertEqual(old['nodes'][0]['pure_nash_profiles'],['XX'])
        self.assertEqual(joint['root_expected_owner_payoffs'],['9','2'])
        self.assertEqual(joint['root_expected_resident_value'],'4')
        xx=root['outcomes']['XX']
        self.assertEqual(xx['selected_resident_action'],'move')
        self.assertEqual(xx['current_utility_myopic_action'],'stay')
        self.assertEqual(xx['actions']['move']['current_resident_net_utility'],'-1')
        self.assertEqual(xx['actions']['move']['resident_action_value'],'2')
        self.assertEqual(xx['actions']['stay']['resident_action_value'],'0')

    def test_ties_mixing_and_discounted_objectives(self):
        from validation.bilateral_joint_policy.run_checks import evaluate
        cases=evaluate()['scenarios']
        stay,move=[cases['resident_tie_'+a] for a in ('stay','move')]
        self.assertEqual(stay['root_expected_resident_value'],move['root_expected_resident_value'])
        self.assertNotEqual(stay['root_expected_owner_payoffs'],move['root_expected_owner_payoffs'])
        self.assertEqual(stay['nodes'][0]['outcomes']['XX']['optimal_resident_actions'],['stay','move'])
        mixed=cases['mixed_owners']
        self.assertEqual(mixed['nodes'][0]['extraction_probabilities'],['1/2','1/2'])
        self.assertEqual(mixed['root_expected_resident_value'],'33/4')
        self.assertEqual(mixed['nodes'][0]['owner_one_step_deviation_gains'],[['0','0'],['0','0']])
        self.assertEqual(sum(map(F,mixed['root_expected_terminal_population'])),1)
        discounted=cases['myopic_resident_discount']['nodes'][0]
        self.assertEqual(discounted['expected_resident_value'],'0')
        self.assertEqual(discounted['expected_moving_cost'],'0')

    def test_single_period_and_zero_resident_discount_match_myopic_owner_game(self):
        for h, delta in ((1, 1), (1, F(2,3)), (3, 0)):
            args = dict(horizon=h, admission_slots=(1,1), extraction_gains=(3,3))
            joint = self.run_game(resident_discount=delta, **args)
            old = myopic(residents(2)[:1], **args)
            self.assertEqual(joint['root_expected_owner_payoffs'], old['root_expected_owner_payoffs'])
            self.assertEqual(joint['nodes'][0]['extraction_probabilities'], old['nodes'][0]['extraction_probabilities'])
            for node in joint['nodes']:
                for outcome in node.get('outcomes', {}).values():
                    if delta == 0 or node['remaining_periods'] == 1:
                        self.assertEqual(outcome['selected_resident_action'], outcome['current_utility_myopic_action'])

    def test_every_feasible_action_and_equilibrium_incentive(self):
        for delta in (0, F(2,3), 1):
            report = self.run_game(resident_discount=delta, owner_discounts=(F(1,2),1))
            nodes = {n['id']:n for n in report['nodes']}
            self.assertEqual(len(nodes), len({(n['remaining_periods'],n['jurisdiction'],n['liquid_resources']) for n in nodes.values()}))
            for node in nodes.values():
                self.assertEqual(F(node['expected_moving_cost'])+F(node['expected_remaining_liquid_resources']),F(node['liquid_resources']))
                if not node['remaining_periods']: continue
                self.assertEqual(sum(map(F,node['profile_probabilities'].values())), 1)
                self.assertTrue(all(F(g)<=0 for row in node['owner_one_step_deviation_gains'] for g in row))
                resident, owner = F(0), [F(0), F(0)]
                for profile, out in node['outcomes'].items():
                    self.assertEqual(set(out['actions']), {'stay','move'} if F(node['liquid_resources'])>=1 else {'stay'})
                    for action, edge in out['actions'].items():
                        next_node = nodes[edge['successor']]
                        self.assertEqual(next_node['remaining_periods'],node['remaining_periods']-1)
                        self.assertEqual(next_node['jurisdiction'],node['jurisdiction'] if action=='stay' else 1-node['jurisdiction'])
                        self.assertEqual(F(edge['resident_action_value']),F(edge['current_resident_net_utility'])+delta*F(next_node['expected_resident_value']))
                    best=max(F(e['resident_action_value']) for e in out['actions'].values())
                    self.assertEqual(set(out['optimal_resident_actions']),{a for a,e in out['actions'].items() if F(e['resident_action_value'])==best})
                    for action,gain in out['resident_one_step_deviation_gains'].items():
                        self.assertEqual(F(gain),F(out['actions'][action]['resident_action_value'])-best)
                        self.assertLessEqual(F(gain),0)
                    self.assertIn(out['selected_resident_action'],out['optimal_resident_actions'])
                    weight=F(node['profile_probabilities'][profile])
                    resident+=weight*best
                    for i in (0,1): owner[i]+=weight*F(out['augmented_owner_payoffs'][i])
                self.assertEqual(resident,F(node['expected_resident_value']))
                self.assertEqual(owner,list(map(F,node['expected_owner_payoffs'])))

    def test_counterfactuals_and_maximum_state_bound(self):
        r=self.run_game(residents(8)[:1],horizon=8)
        self.assertEqual(r['state_count'],45)
        self.assertEqual(r['decision_state_count'],36)
        free=self.run_game([dict(residents(0)[0],moving_cost=0)],horizon=8)
        self.assertEqual(free['state_count'],17)
        for n in free['nodes']:
            for out in n.get('outcomes',{}).values(): self.assertEqual(set(out['actions']),{'stay','move'})

    def test_permissions_closed_admission_and_funds(self):
        for changes, kwargs in (({'departure_allowed':False},{}),({'admissible':False},{}),({'liquid_resources':0},{}),({}, {'admission_slots':(1,0)})):
            report=self.run_game([dict(residents(2)[0],**changes)],**kwargs)
            self.assertEqual(report['root_expected_terminal_population'],['1','0'])
            self.assertEqual(report['state_count'],4)
            for n in report['nodes']:
                for out in n.get('outcomes',{}).values(): self.assertEqual(list(out['actions']),['stay'])

    def test_terminal_contract_and_input_preservation(self):
        people=residents(2)[:1]; before=deepcopy(people)
        r=self.run_game(people,horizon=0)
        self.assertEqual(people,before)
        self.assertEqual(r['state_count'],1)
        self.assertEqual(r['root_expected_owner_payoffs'],['0','0'])
        self.assertEqual(r['root_expected_resident_value'],'0')
        self.assertEqual(r['nodes'][0]['expected_remaining_liquid_resources'],'2')
        self.assertNotIn('outcomes',r['nodes'][0])
        self.assertNotEqual(r['input_sha256'], self.run_game(horizon=0,tie_break='move')['input_sha256'])
        self.assertTrue(r['selected_joint_equilibrium_solved'])
        self.assertTrue(r['single_resident_only'])
        for key in ('empirical_data_used','calendar_time_calibrated','whole_society_validated','complete_dynamic_equilibrium_set'):
            self.assertIs(r[key],False)

    def test_exact_signed_owner_accounts(self):
        people=[dict(residents(0)[0], owner_net_receipts=(-2,3))]
        r=self.run_game(people,horizon=2,exposures=(F(1,2),0),policy_biases=(-1,2),owner_discounts=(F(1,2),0))
        root=r['nodes'][0]
        edge=root['outcomes']['XX']['actions']['stay']
        self.assertEqual(edge['immediate_owner_payoffs'],['-1/2','2'])
        self.assertEqual(root['expected_owner_payoffs'][1],'2')

    def test_reject_invalid_inputs_even_at_zero_horizon(self):
        for field, values in {'horizon':(-1,9,True,1.0),'resident_discount':(-1,2,True,0.5,'1',F(1,1<<128)),
                'tie_break':('random',True,None),'equilibrium_order':(('RR',)*4,('RR','RX','XR'),None),
                'admission_slots':((True,1),(17,1),(-1,1)), 'owner_discounts':((2,1),(0.5,1)),
                'extraction_gains':((-1,0),(True,1))}.items():
            for value in values:
                with self.subTest(field=field,value=value),self.assertRaises(ValueError): self.run_game(**{field:value})
        for people in ([], residents(), [dict(residents(0)[0],extra=1)], [dict(residents(0)[0],utility=((0,1),(0,0)))], [dict(residents(0)[0],moving_cost=-1)]):
            with self.assertRaises(ValueError): self.run_game(people,horizon=0)
        with self.assertRaises(ValueError): _bounded(F(1<<8192))
        self.assertEqual(_bounded(F((1<<8192)-1)),F((1<<8192)-1))


if __name__=='__main__': unittest.main()
