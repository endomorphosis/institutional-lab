from copy import deepcopy
from fractions import Fraction as F
import unittest

from institutional_lab.bilateral_joint_residents import (
    solve_bilateral_joint_residents as solve, _bounded, _select, APPLICATIONS)
from institutional_lab.bilateral_joint_policy import solve_bilateral_joint_policy
from validation.bilateral_joint_residents.run_checks import residents, evaluate


class BilateralJointResidentsTests(unittest.TestCase):
    def run_game(self, people=None, **kwargs):
        args=dict(horizon=2,admission_slots=(1,1),extraction_gains=(1,1))
        args.update(kwargs)
        return solve(residents() if people is None else people, **args)

    def test_strategic_admission_and_current_loss_application(self):
        cases=evaluate()['scenarios'];scarce=cases['strategic_scarcity'];open_=cases['strategic_open']
        root=scarce['nodes'][0];out=root['outcomes']['XR']
        self.assertEqual(root['owner_equilibrium']['selected_pure_profile'],'XR')
        self.assertEqual(out['resident_equilibrium']['pure_nash_profiles'],['AA'])
        self.assertEqual(out['resident_equilibrium']['selected_pure_profile'],'AA')
        edges=out['application_profiles']
        self.assertEqual([edges[a]['resident_action_values'] for a in APPLICATIONS],
                         [['7','0'],['4','9'],['5','2'],['5','2']])
        self.assertEqual(edges['SA']['current_resident_net_utilities'][0],'2')
        self.assertEqual(edges['AA']['current_resident_net_utilities'][0],'1')
        self.assertEqual(edges['AA']['rejected_to'],[[],[1]])
        self.assertEqual(scarce['root_expected_owner_payoffs'],['11','4'])
        self.assertEqual(scarce['root_expected_resident_values'],['5','2'])
        self.assertEqual(open_['nodes'][0]['owner_equilibrium']['selected_pure_profile'],'RR')
        self.assertEqual(open_['root_expected_owner_payoffs'],['9','0'])
        self.assertEqual(open_['root_expected_resident_values'],['7','9'])

    def test_dynamic_resident_mixing_in_off_path_subgame(self):
        report=evaluate()['scenarios']['mixed_resident_continuation']
        node=next(n for n in report['nodes'] if n['remaining_periods']==2
                  and n['jurisdictions']==[0,1] and n['liquid_resources']==['2','4'])
        out=node['outcomes']['XR'];eq=out['resident_equilibrium']
        self.assertEqual([out['application_profiles'][a]['resident_action_values'] for a in APPLICATIONS],
                         [['0','6'],['2','7'],['-1','6'],['4','5']])
        self.assertEqual(eq['pure_nash_profiles'],[])
        self.assertEqual(eq['second_action_probabilities'],['1/2','1/3'])
        self.assertEqual(eq['expected_payoffs'],['2/3','6'])
        self.assertEqual(eq['one_step_deviation_gains'],[{'S':'0','A':'0'}]*2)

    def test_dynamic_owner_mixing_under_scarcity(self):
        cases=evaluate()['scenarios'];mixed=cases['mixed_owners_scarce']
        self.assertEqual(mixed['nodes'][0]['owner_equilibrium']['second_action_probabilities'],['2/7','1/8'])
        self.assertEqual(mixed['root_expected_owner_payoffs'],['17/4','4'])
        self.assertEqual(mixed['root_expected_resident_values'],['149/56','15/4'])
        self.assertEqual(cases['mixed_owners_open']['nodes'][0]['owner_equilibrium']['selected_pure_profile'],'XR')

    def test_binding_quota_allocates_by_priority_not_input_or_id_order(self):
        cases=evaluate()['scenarios']
        scarce,open_=cases['scarce_admission'],cases['open_admission']
        self.assertEqual(scarce['root_expected_resident_values'],['3','0'])
        self.assertEqual(open_['root_expected_resident_values'],['3','3'])
        self.assertEqual(scarce['root_expected_terminal_population'],['1','1'])
        self.assertEqual(open_['root_expected_terminal_population'],['0','2'])
        reversed_=cases['reversed_priority']
        self.assertEqual(reversed_['resident_order'],['a','b'])
        self.assertEqual(reversed_['root_expected_resident_values'],['0','3'])
        self.assertEqual(self.run_game(list(reversed(residents()))),self.run_game())

    def test_rejected_application_is_distinct_and_free(self):
        root=evaluate()['scenarios']['rejected_application_tie']['nodes'][0]
        for out in root['outcomes'].values():
            eq=out['resident_equilibrium']
            self.assertEqual(eq['pure_nash_profiles'],['AS','AA'])
            self.assertEqual(eq['selected_pure_profile'],'AA')
            edge=out['application_profiles']['AA']
            self.assertEqual(edge['admitted_to'],[[],[0]])
            self.assertEqual(edge['rejected_to'],[[],[1]])
            self.assertEqual(edge['moving_costs'],['1','0'])
            self.assertEqual(edge['successor'],out['application_profiles']['AS']['successor'])
            self.assertEqual(eq['one_step_deviation_gains'][1],{'S':'0','A':'0'})

    def test_quotas_renew_and_departures_do_not_net_capacity(self):
        cases=evaluate()['scenarios']
        renewed=cases['renewed_quota']
        self.assertEqual(renewed['root_expected_terminal_population'],['0','2'])
        self.assertEqual(renewed['root_expected_resident_values'],['7','3'])
        two_way=cases['simultaneous_two_way']
        self.assertEqual(two_way['root_expected_terminal_population'],['1','1'])
        edge=two_way['nodes'][0]['outcomes']['RR']['application_profiles']['AA']
        self.assertEqual(edge['admitted_to'],[[1],[0]])
        self.assertEqual(edge['moving_costs'],['1','1'])
        blocked=self.run_game([dict(r,origin=i) for i,r in enumerate(residents())],horizon=1,admission_slots=(0,1))
        self.assertEqual(blocked['nodes'][0]['can_apply'],[True,False])
        self.assertEqual(set(blocked['nodes'][0]['outcomes']['RR']['application_profiles']),{'SS','AS'})

    def test_all_states_actions_and_deviations(self):
        r=self.run_game(owner_discounts=(F(1,2),1),resident_discount=F(2,3))
        nodes={n['id']:n for n in r['nodes']}
        self.assertEqual(len(nodes),len({(n['remaining_periods'],tuple(n['jurisdictions']),tuple(n['liquid_resources'])) for n in nodes.values()}))
        for node in nodes.values():
            for i in (0,1):
                self.assertEqual(F(node['expected_moving_costs'][i])+F(node['expected_remaining_liquid_resources'][i]),F(node['liquid_resources'][i]))
            if not node['remaining_periods']:continue
            owners=node['owner_equilibrium']
            self.assertEqual(sum(map(F,owners['profile_probabilities'].values())),1)
            for out in node['outcomes'].values():
                eq=out['resident_equilibrium'];edges=out['application_profiles']
                self.assertEqual(sum(map(F,eq['profile_probabilities'].values())),1)
                self.assertEqual(set(edges),{a for a in APPLICATIONS if all(a[i]=='S' or node['can_apply'][i] for i in (0,1))})
                for action,edge in edges.items():
                    nxt=nodes[edge['successor']]
                    self.assertEqual(nxt['remaining_periods'],node['remaining_periods']-1)
                    for i in (0,1):
                        self.assertEqual(F(edge['resident_action_values'][i]),F(edge['current_resident_net_utilities'][i])+F(2,3)*F(nxt['expected_resident_values'][i]))
                        self.assertEqual(F(nxt['liquid_resources'][i]),F(node['liquid_resources'][i])-F(edge['moving_costs'][i]))
                for i in (0,1):
                    value=sum(F(eq['profile_probabilities'][a])*F(edges[a]['resident_action_values'][i]) for a in edges)
                    self.assertEqual(value,F(out['expected_resident_values'][i]))
            for eq in [owners]+[o['resident_equilibrium'] for o in node['outcomes'].values()]:
                for i,row in enumerate(eq['one_step_deviation_gains']):
                    for action,gain in row.items():
                        self.assertEqual(F(gain),F(eq['pure_action_values'][i][action])-F(eq['expected_payoffs'][i]))
                        self.assertLessEqual(F(gain),0)

    def test_mixed_binary_selection_and_reduced_games(self):
        matrix=dict(zip(APPLICATIONS,((1,-1),(-1,1),(-1,1),(1,-1))))
        eq=_select(matrix,APPLICATIONS,APPLICATIONS)
        self.assertIsNone(eq['selected_pure_profile'])
        self.assertEqual(eq['second_action_probabilities'],(F(1,2),F(1,2)))
        self.assertEqual(eq['expected_payoffs'],(0,0))
        for available in (('SS',),('SS','SA'),('SS','AS')):
            eq=_select({a:matrix[a] for a in available},APPLICATIONS,APPLICATIONS)
            self.assertIn(eq['selected_pure_profile'],available)
            self.assertEqual(sum(eq['profile_probabilities'].values()),1)

    def test_active_resident_reduces_to_single_resident_joint_game(self):
        person=dict(residents(4)[0],utility=((4,0),(4,0)))
        inactive=dict(residents(0)[1],utility=((0,0),(0,0)),owner_net_receipts=(0,0),departure_allowed=False)
        for h in range(5):
            args=dict(horizon=h,admission_slots=(1,1),extraction_gains=(1,1))
            pair=solve([person,inactive],**args)
            single=solve_bilateral_joint_policy([person],**args)
            self.assertEqual(pair['root_expected_owner_payoffs'],single['root_expected_owner_payoffs'])
            self.assertEqual(pair['root_expected_resident_values'],[single['root_expected_resident_value'],'0'])

    def test_indifference_selection_changes_allocation_not_utility(self):
        cases=evaluate()['scenarios'];stay,apply=[cases['indifferent_'+a] for a in ('stay','apply')]
        self.assertEqual(stay['root_expected_resident_values'],apply['root_expected_resident_values'])
        self.assertNotEqual(stay['root_expected_terminal_population'],apply['root_expected_terminal_population'])
        self.assertNotEqual(stay['root_expected_owner_payoffs'],apply['root_expected_owner_payoffs'])

    def test_closed_permissions_and_unaffordable_actions(self):
        for key,value in (('departure_allowed',False),('admissible',False),('liquid_resources',0)):
            r=self.run_game([dict(p,**{key:value}) for p in residents()])
            self.assertEqual(r['state_count'],3)
            for n in r['nodes']:
                if n['remaining_periods']:
                    self.assertEqual(n['can_apply'],[False,False])
                    for o in n['outcomes'].values():self.assertEqual(list(o['application_profiles']),['SS'])
        self.assertEqual(evaluate()['scenarios']['closed_admission']['root_expected_terminal_population'],['2','0'])

    def test_maximum_states_and_zero_cost_merging(self):
        r=self.run_game(residents(4),horizon=4,admission_slots=(2,2))
        self.assertEqual(r['state_count'],55)
        self.assertEqual(r['decision_state_count'],30)
        free=self.run_game([dict(p,moving_cost=0) for p in residents(0)],horizon=4,admission_slots=(2,2))
        self.assertEqual(free['state_count'],17)
        for n in free['nodes']:
            for o in n.get('outcomes',{}).values():self.assertEqual(set(o['application_profiles']),set(APPLICATIONS))

    def test_zero_horizon_validation_input_detachment_and_claims(self):
        people=residents();before=deepcopy(people)
        r=self.run_game(people,horizon=0)
        self.assertEqual(people,before)
        self.assertEqual(r['state_count'],1)
        self.assertEqual(r['root_expected_owner_payoffs'],['0','0'])
        self.assertEqual(r['root_expected_resident_values'],['0','0'])
        self.assertEqual(r['nodes'][0]['expected_remaining_liquid_resources'],['2','2'])
        people[0]['utility']=((99,99),(99,99))
        self.assertEqual(r['inputs']['residents'][0]['utility'],[['0','0'],['4','4']])
        self.assertTrue(r['selected_joint_equilibrium_solved'])
        self.assertTrue(r['strategic_admission_applications'])
        for key in ('empirical_data_used','calendar_time_calibrated','whole_society_validated','complete_dynamic_equilibrium_set'):
            self.assertIs(r[key],False)

    def test_invalid_inputs_and_arithmetic_budgets(self):
        for key,values in {'horizon':(-1,5,True,1.0),'resident_discount':(-1,2,True,0.5,'1',F(1,1<<128)),
                'application_order':(('SS',)*4,('SS','SA','AS'),None,True),
                'equilibrium_order':(('RR',)*4,('RR','RX','XR'),None),
                'admission_slots':((True,1),(17,1),(-1,1)), 'owner_discounts':((2,1),(0.5,1)),
                'extraction_gains':((-1,0),(True,1))}.items():
            for value in values:
                with self.subTest(key=key,value=value),self.assertRaises(ValueError):self.run_game(**{key:value})
        for people in (None,[],residents()[:1],residents()+residents()[:1],[residents()[0]]*2):
            with self.assertRaises(ValueError):self.run_game(people if people is not None else {},horizon=0)
        for field,value in (('utility',((0,1),(0,0))),('moving_cost',-1),('priority',True),('origin',False),('departure_allowed',1),('extra',0)):
            with self.subTest(field=field),self.assertRaises(ValueError):self.run_game([dict(residents()[0],**{field:value}),residents()[1]],horizon=0)
        with self.assertRaises(ValueError):_bounded(F(1<<8192))
        self.assertEqual(_bounded(F((1<<8192)-1)),F((1<<8192)-1))


if __name__=='__main__':unittest.main()
