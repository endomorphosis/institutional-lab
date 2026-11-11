from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import random
import unittest

from institutional_lab.bilateral_resident_planning import plan_bilateral_residents as plan, _bounded
from institutional_lab.bilateral_resident_dynamics import simulate_bilateral_residents as simulate
from validation.bilateral_resident_dynamics.run_checks import residents
from validation.bilateral_resident_planning.run_checks import investment_resident


class BilateralResidentPlanningTests(unittest.TestCase):
    def run_plan(self, people=None, **kwargs):
        arguments = dict(policies=('XR', 'RX', 'RX'), admission_slots=(2, 2), extraction_gains=(3, 3))
        arguments.update(kwargs)
        return plan(residents(1)[:1] if people is None else people, **arguments)

    def test_preserving_liquidity_can_dominate_an_immediate_exit(self):
        result = self.run_plan()
        person = result['resident_plans']['resident_0']
        self.assertEqual((person['optimal_value'], person['myopic_value'], person['myopic_regret']), ('8','3','5'))
        self.assertEqual([x['actions']['resident_0'] for x in result['optimal']['history']], ['stay']*3)
        self.assertEqual(result['myopic']['history'][0]['actions']['resident_0'], 'move')
        self.assertEqual(result['optimal']['remaining_liquid_resources']['resident_0'], '1')
        self.assertEqual(result['myopic']['remaining_liquid_resources']['resident_0'], '0')
        self.assertEqual(result['optimal']['cumulative_owner_payoffs'], ['15','6'])
        self.assertEqual(result['myopic']['cumulative_owner_payoffs'], ['3','9'])

    def test_investment_move_can_require_a_current_utility_loss(self):
        result = self.run_plan(investment_resident(), policies=('RR',)*3)
        person = result['resident_plans']['resident_0']
        self.assertEqual((person['optimal_value'], person['myopic_value']), ('3','0'))
        first = result['optimal']['history'][0]
        self.assertEqual(first['actions']['resident_0'], 'move')
        self.assertEqual(first['resident_net_utilities']['resident_0'], '-1')
        discounted = self.run_plan(investment_resident(), policies=('RR',)*3,
                                  resident_discounts={'resident_0': F(1,4)})
        self.assertEqual(discounted['resident_plans']['resident_0']['optimal_value'], '0')
        self.assertEqual([h['actions']['resident_0'] for h in discounted['optimal']['history']], ['stay']*3)

    def test_tie_selection_changes_owner_accounts_not_resident_optimum(self):
        people = [dict(investment_resident()[0], moving_cost=4, liquid_resources=4)]
        stay = self.run_plan(people, policies=('RR',)*2)
        move = self.run_plan(people, policies=('RR',)*2, tie_break='move')
        for report in (stay, move):
            root = report['resident_plans']['resident_0']['nodes'][0]
            self.assertEqual(root['optimal_actions'], ['stay', 'move'])
            self.assertEqual(root['optimal_value'], '0')
        self.assertNotEqual(stay['optimal']['final_jurisdiction'], move['optimal']['final_jurisdiction'])
        self.assertNotEqual(stay['optimal']['cumulative_owner_payoffs'], move['optimal']['cumulative_owner_payoffs'])
        self.assertNotEqual(stay['input_sha256'], move['input_sha256'])

    def test_one_period_or_zero_discount_stay_tie_matches_myopia(self):
        for policies, delta in ((('XR',), 1), (('XR','RX','RR','XX'), 0)):
            report = self.run_plan(residents(4), policies=policies,
                                   resident_discounts={r['id']: delta for r in residents()})
            for label, person in report['resident_plans'].items():
                self.assertEqual(person['myopic_regret'], '0')
                for node in person['nodes']:
                    if 'actions' in node:
                        self.assertEqual(node['selected_action'], node['myopic_action'])
            self.assertEqual(report['optimal'], report['myopic'])

    def test_complete_states_and_bellman_regret_decomposition(self):
        for people, delta, quotas in product((residents(2), investment_resident()),
                                             (0, F(2,3), 1), ((0,0),(2,0),(2,2))):
            report = self.run_plan(people, policies=('XR','RX','RR','XX'), admission_slots=quotas,
                                   resident_discounts={r['id']: delta for r in people})
            for row in people:
                label = row['id']
                person = report['resident_plans'][label]
                nodes = {n['id']: n for n in person['nodes']}
                seen, keys = {person['root']}, set()
                for node in nodes.values():
                    key = node['period'], node['jurisdiction'], node['liquid_resources']
                    self.assertNotIn(key, keys)
                    keys.add(key)
                    if node['period'] == 4:
                        self.assertEqual(node['optimal_value'], '0')
                        continue
                    qs = {}
                    for action, edge in node['actions'].items():
                        child = nodes[edge['successor']]
                        seen.add(child['id'])
                        self.assertEqual(child['period'], node['period']+1)
                        self.assertEqual(child['jurisdiction'], node['jurisdiction'] ^ (action == 'move'))
                        self.assertEqual(F(node['liquid_resources'])-F(edge['moving_cost']), F(child['liquid_resources']))
                        qs[action] = F(edge['current_net_utility'])+delta*F(child['optimal_value'])
                        self.assertEqual(qs[action], F(edge['value']))
                    self.assertEqual(F(node['optimal_value']), max(qs.values()))
                    self.assertEqual(node['optimal_actions'], [a for a,v in qs.items() if v == max(qs.values())])
                    self.assertEqual(F(node['myopic_action_loss']), max(qs.values())-qs[node['myopic_action']])
                self.assertEqual(seen, set(nodes))
                losses = sum(F(h['resident_discount_factors'][label])*F(h['bellman_action_losses'][label]) for h in report['myopic']['history'])
                self.assertEqual(losses, F(person['myopic_regret']))
                self.assertEqual(report['optimal']['discounted_bellman_losses'][label], '0')

    def test_small_plans_match_exhaustive_feasible_action_sequences(self):
        rng = random.Random(81702)
        for _ in range(100):
            horizon = rng.randrange(6)
            policies = tuple(rng.choice(('RR','RX','XR','XX')) for _ in range(horizon))
            utilities = tuple((r, r-rng.randrange(5)) for r in (rng.randrange(-2,6),rng.randrange(-2,6)))
            row = dict(residents()[0], utility=utilities, origin=rng.randrange(2),
                       moving_cost=rng.randrange(4), liquid_resources=rng.randrange(6))
            delta = rng.choice((F(0),F(1,2),F(2,3),F(1)))
            quotas = rng.choice(((0,0),(1,0),(0,1),(1,1)))
            values = []
            for decisions in product((0,1), repeat=horizon):
                location, funds, total = row['origin'], row['liquid_resources'], F(0)
                for t, move in enumerate(decisions):
                    if move:
                        if not quotas[1-location] or funds < row['moving_cost']: break
                        funds -= row['moving_cost']
                        location = 1-location
                    total += delta**t*(utilities[location][int(policies[t][location]=='X')]-move*row['moving_cost'])
                else: values.append(total)
            report = self.run_plan([row], policies=policies, admission_slots=quotas,
                                   resident_discounts={'resident_0': delta})
            self.assertEqual(F(report['resident_plans']['resident_0']['optimal_value']), max(values))

    def test_myopic_accounts_match_predecessor_with_signed_receipts(self):
        people = [dict(r, owner_net_receipts=(-2,3)) for r in residents(2)]
        args = dict(policies=('XR','RX','RR','XX'), admission_slots=(2,0), extraction_gains=(3,2),
                    exposures=(F(1,2),0), policy_biases=(-1,2), owner_discounts=(F(2,3),0))
        report = plan(people, **args)
        old = simulate(people, **args)
        for key in ('final_jurisdiction','final_population','remaining_liquid_resources','cumulative_moving_costs',
                    'cumulative_resident_net_utilities','cumulative_owner_payoffs','cumulative_discounted_owner_payoffs'):
            self.assertEqual(report['myopic'][key], old[key])

    def test_permissions_affordability_and_closed_destination(self):
        for change in (dict(departure_allowed=False), dict(admissible=False), dict(liquid_resources=0)):
            report = self.run_plan([dict(residents()[0], **change)])
            self.assertTrue(all(list(n['actions'])==['stay'] for n in report['resident_plans']['resident_0']['nodes'] if 'actions' in n))
        closed = self.run_plan(admission_slots=(2,0))
        self.assertEqual(closed['resident_plans']['resident_0']['myopic_regret'], '0')
        self.assertEqual(closed['optimal']['final_jurisdiction']['resident_0'], 0)

    def test_maximum_horizon_population_and_free_moves(self):
        people = [dict(residents(64)[i%2], id='r'+str(i), priority=i) for i in range(16)]
        report = self.run_plan(people, policies=('XR','RX')*32, admission_slots=(16,16))
        self.assertEqual(sum(report['optimal']['final_population']), 16)
        self.assertTrue(all(p['state_count']==2145 for p in report['resident_plans'].values()))
        free = self.run_plan([dict(residents(0)[0], moving_cost=0)], policies=('RR',)*64)
        self.assertEqual(free['resident_plans']['resident_0']['state_count'], 129)
        self.assertEqual(free['resident_plans']['resident_0']['optimal_value'], '256')
        self.assertEqual(free['optimal']['cumulative_moving_costs']['resident_0'], '0')

    def test_zero_horizon_and_scope(self):
        report = self.run_plan(policies=())
        self.assertEqual(report['resident_plans']['resident_0']['state_count'], 1)
        self.assertEqual(report['optimal']['history'], [])
        self.assertEqual(report['optimal']['final_jurisdiction'], {'resident_0':0})
        self.assertEqual(report['optimal']['cumulative_owner_payoffs'], ['0','0'])
        self.assertTrue(report['forward_looking_residents'])
        for key in ('joint_owner_resident_equilibrium_solved', 'admission_competition_modeled',
                    'empirical_data_used','calendar_time_calibrated','whole_society_validated'):
            self.assertFalse(report[key])

    def test_order_invariance_and_input_detachment(self):
        people = residents(2)
        before = deepcopy(people)
        discounts = {'resident_1':F(2,3), 'resident_0':F(1,2)}
        result = self.run_plan(people, resident_discounts=discounts)
        self.assertEqual(result, self.run_plan(list(reversed(people)), resident_discounts=dict(reversed(list(discounts.items())))))
        self.assertEqual(people,before)
        result['inputs']['residents'][0]['utility'][0][0] = '999'
        self.assertEqual(people,before)
        self.assertEqual(discounts, {'resident_1':F(2,3), 'resident_0':F(1,2)})

    def test_strict_validation_including_unmodeled_rationing(self):
        for quotas in ((1,2),(2,1),(True,2),(2.0,2)):
            with self.assertRaises(ValueError): self.run_plan(residents(), admission_slots=quotas)
        for delta in (True, 0.5, '1', -1, 2, 2**128):
            with self.assertRaises(ValueError): self.run_plan(resident_discounts={'resident_0':delta})
        for bad in ({}, {'wrong':1}, {'resident_0':1, 'extra':1}, [1], '1'):
            with self.assertRaises(ValueError): self.run_plan(resident_discounts=bad)
        for tie in (True, None, [], 'first', 1):
            with self.assertRaises(ValueError): self.run_plan(tie_break=tie)
        for policies in (None,'RR',('RR',)*65,('RX','bad'),(True,)):
            with self.assertRaises(ValueError): self.run_plan(policies=policies)
        with self.assertRaises(ValueError): plan(None, policies=(), admission_slots=(0,0), extraction_gains=(0,0))
        with self.assertRaises(ValueError): self.run_plan([dict(residents()[0], utility=((0,1),(0,0)))])
        with self.assertRaises(ValueError): self.run_plan(extraction_gains=(-1,0))
        with self.assertRaises(ValueError): self.run_plan(owner_discounts=(F(3,2),1))

    def test_fractional_derived_funds_and_bounded_arithmetic(self):
        people = [dict(residents()[0], liquid_resources=F(1,2**127-1), moving_cost=F(1,2**127+1))]
        report = self.run_plan(people, policies=('XR','RR'))
        self.assertTrue(any(F(n['liquid_resources']).denominator.bit_length()>128 for n in report['resident_plans']['resident_0']['nodes']))
        with self.assertRaisesRegex(ValueError,'bit budget'): _bounded(F(1,2**8192))
        with self.assertRaisesRegex(ValueError,'bit budget'): self.run_plan([dict(residents()[0], liquid_resources=2**128)])


if __name__=='__main__': unittest.main()
