from copy import deepcopy
from fractions import Fraction as F
from itertools import product
import unittest

from institutional_lab.bilateral_dynamic_policy import solve_bilateral_dynamic_policy as solve, _bounded
from institutional_lab.bilateral_resident_dynamics import simulate_bilateral_residents as simulate
from validation.bilateral_dynamic_policy.run_checks import mixed_residents
from validation.bilateral_resident_dynamics.run_checks import residents

PROFILES = ('RR', 'RX', 'XR', 'XX')


class BilateralDynamicPolicyTests(unittest.TestCase):
    def run_game(self, people=None, **kwargs):
        args = dict(horizon=3, admission_slots=(1, 1), extraction_gains=(3, 3))
        args.update(kwargs)
        return solve(residents(2) if people is None else people, **args)

    def selected_path(self, report):
        nodes = {n['id']: n for n in report['nodes']}
        node, path = nodes[report['root']], []
        while node['remaining_periods']:
            profile = node['selected_pure_profile']
            self.assertIsNotNone(profile)
            path.append(profile)
            node = nodes[node['outcomes'][profile]['successor']]
        return path

    def test_horizon_changes_incentive_with_persistent_resources(self):
        one, two, three = [self.run_game(horizon=h) for h in (1, 2, 3)]
        self.assertEqual(self.selected_path(one), ['RR'])
        self.assertEqual(self.selected_path(two), ['RR', 'RR'])
        self.assertEqual(self.selected_path(three), ['XR', 'RX', 'XX'])
        self.assertEqual(three['nodes'][0]['pure_nash_profiles'], ['XR'])
        self.assertEqual(three['root_expected_owner_payoffs'], ['14', '19'])
        trajectory = simulate(residents(2), policies=self.selected_path(three),
            admission_slots=(1, 1), extraction_gains=(3, 3))
        self.assertEqual(three['root_expected_owner_payoffs'], trajectory['cumulative_discounted_owner_payoffs'])
        root = three['nodes'][0]
        self.assertEqual(root['expected_resident_net_utilities'], trajectory['cumulative_resident_net_utilities'])
        self.assertEqual(root['expected_resident_moving_costs'], trajectory['cumulative_moving_costs'])

    def test_explicit_selection_changes_earlier_incentives(self):
        default = self.run_game()
        other = self.run_game(equilibrium_order=tuple(reversed(PROFILES)))
        self.assertEqual(self.selected_path(other), ['XX']*3)
        self.assertEqual(other['root_expected_owner_payoffs'], ['21', '21'])
        self.assertNotEqual(default['input_sha256'], other['input_sha256'])
        self.assertEqual(other['nodes'][0]['pure_nash_profiles'], ['RR', 'XX'])
        self.assertFalse(other['complete_dynamic_equilibrium_set'])

    def test_no_pure_game_has_interior_mixing_and_fractional_expected_population(self):
        report = self.run_game(mixed_residents(), extraction_gains=(3, 2))
        root = report['nodes'][0]
        self.assertEqual(root['pure_nash_profiles'], [])
        self.assertIsNone(root['selected_pure_profile'])
        self.assertEqual(root['extraction_probabilities'], ['79/197', '239/784'])
        self.assertEqual(root['one_step_deviation_gains'], [['0', '0'], ['0', '0']])
        self.assertEqual(sum(map(F, root['profile_probabilities'].values())), 1)
        self.assertEqual(sum(map(F, report['root_expected_terminal_population'])), 2)
        self.assertNotEqual(F(report['root_expected_terminal_population'][0]).denominator, 1)

    def test_every_node_has_bellman_values_and_no_profitable_one_step_deviation(self):
        for people, discounts in product((residents(2), mixed_residents()), ((1, 1), (F(1, 2), F(2, 3)), (0, 1))):
            report = self.run_game(people, owner_discounts=discounts)
            nodes = {n['id']: n for n in report['nodes']}
            keys = set()
            for n in nodes.values():
                key = (n['remaining_periods'], tuple(n['locations'].items()), tuple(n['liquid_resources'].items()))
                self.assertNotIn(key, keys)
                keys.add(key)
                if not n['remaining_periods']:
                    self.assertEqual(n['expected_owner_payoffs'], ['0', '0'])
                    continue
                p, q = map(F, n['extraction_probabilities'])
                weights = ((1-p)*(1-q), (1-p)*q, p*(1-q), p*q)
                for i in (0, 1):
                    total = F(0)
                    for a, w in zip(PROFILES, weights):
                        o = n['outcomes'][a]
                        child = nodes[o['successor']]
                        self.assertEqual(child['remaining_periods'], n['remaining_periods']-1)
                        expected = F(o['immediate_owner_payoffs'][i])+discounts[i]*F(child['expected_owner_payoffs'][i])
                        self.assertEqual(expected, F(o['augmented_owner_payoffs'][i]))
                        total += w*expected
                    self.assertEqual(total, F(n['expected_owner_payoffs'][i]))
                    self.assertTrue(all(F(x) <= 0 for x in n['one_step_deviation_gains'][i]))
                for label in n['locations']:
                    self.assertGreaterEqual(F(n['expected_resident_moving_costs'][label]), 0)
                    self.assertLessEqual(F(n['expected_resident_moving_costs'][label]), F(n['liquid_resources'][label]))
                    terminal = sum(w*F(nodes[n['outcomes'][a]['successor']]['terminal_jurisdiction_one_probabilities'][label]) for a,w in zip(PROFILES,weights))
                    self.assertEqual(terminal, F(n['terminal_jurisdiction_one_probabilities'][label]))

    def test_all_counterfactual_edges_match_persistent_simulator(self):
        for funds, quota in product((0, 1, 2), ((0, 0), (1, 1), (2, 0))):
            report = self.run_game(residents(funds), admission_slots=quota, owner_discounts=(F(1, 2), 1))
            nodes = {n['id']: n for n in report['nodes']}
            reached = {report['root']}
            for n in nodes.values():
                if not n['remaining_periods']: continue
                people = [dict(r, origin=n['locations'][r['id']], liquid_resources=F(n['liquid_resources'][r['id']])) for r in residents(funds)]
                for a in PROFILES:
                    baseline = simulate(people, policies=(a,), admission_slots=quota, extraction_gains=(3, 3))
                    o = n['outcomes'][a]
                    child = nodes[o['successor']]
                    reached.add(child['id'])
                    self.assertEqual(child['locations'], baseline['final_jurisdiction'])
                    self.assertEqual(child['liquid_resources'], baseline['remaining_liquid_resources'])
                    self.assertEqual(o['immediate_owner_payoffs'], baseline['cumulative_owner_payoffs'])
                    self.assertEqual(o['resident_net_utilities'], baseline['cumulative_resident_net_utilities'])
                    self.assertEqual(o['resident_moving_costs'], baseline['cumulative_moving_costs'])
                    self.assertEqual(o['admitted_to'], baseline['history'][0]['admitted_to'])
            self.assertEqual(reached, set(nodes))

    def test_zero_discounts_equal_one_period_games_at_every_state(self):
        report = self.run_game(owner_discounts=(0, 0))
        self.assertEqual(report['root_expected_owner_payoffs'], ['4', '4'])
        for n in report['nodes']:
            if n['remaining_periods']:
                for o in n['outcomes'].values():
                    self.assertEqual(o['augmented_owner_payoffs'], o['immediate_owner_payoffs'])

    def test_degenerate_zero_exposure_keeps_continuum_but_selects_pure(self):
        report = self.run_game(exposures=(0, 0), policy_biases=(0, 0))
        for n in report['nodes']:
            if n['remaining_periods']:
                self.assertTrue(n['has_continuum'])
                self.assertEqual(n['pure_nash_profiles'], list(PROFILES))
                self.assertEqual(n['selected_pure_profile'], 'RR')
        self.assertEqual(report['root_expected_owner_payoffs'], ['0', '0'])

    def test_zero_horizon_single_resident_and_maximum_contract(self):
        zero = self.run_game(residents()[:1], horizon=0)
        self.assertEqual(zero['state_count'], 1)
        self.assertEqual(zero['decision_state_count'], 0)
        self.assertEqual(zero['root_expected_terminal_population'], ['1', '0'])
        many = [dict(residents()[i%2], id='r'+str(i), priority=i) for i in range(16)]
        maximum = self.run_game(many, horizon=6, admission_slots=(16, 16))
        self.assertLessEqual(maximum['decision_state_count'], (4**6-1)//3)
        self.assertLessEqual(maximum['state_count'], (4**7-1)//3)
        self.assertEqual(sum(map(F, maximum['root_expected_terminal_population'])), 16)

    def test_order_invariance_detachment_and_input_validation(self):
        people = residents(2)
        before = deepcopy(people)
        report = self.run_game(people)
        self.assertEqual(report, self.run_game(list(reversed(people))))
        self.assertEqual(people, before)
        report['inputs']['residents'][0]['utility'][0][0] = '99'
        self.assertEqual(people, before)
        for h in (None, -1, 7, True, 1.0, '2'):
            with self.subTest(h=h), self.assertRaises(ValueError): self.run_game(horizon=h)
        for order in (None, 'RRRXXRXX', ('RR',)*4, ('RR','RX','XR',None), iter(PROFILES), ([],)*4):
            with self.assertRaises(ValueError): self.run_game(equilibrium_order=order)
        for invalid in (None, [], residents()*9):
            with self.assertRaises(ValueError): self.run_game(invalid if invalid is not None else [], horizon=0)
        with self.assertRaises(ValueError): solve(None, horizon=0, admission_slots=(1,1), extraction_gains=(3,3))
        invalid = residents()
        invalid[0]['owner_net_pv'] = invalid[0].pop('owner_net_receipts')
        with self.assertRaisesRegex(ValueError, 'receipts, not PV'): self.run_game(invalid)
        with self.assertRaises(ValueError): self.run_game(owner_discounts=(True, 1))
        with self.assertRaises(ValueError): self.run_game(admission_slots=(True, 1))

    def test_derived_liquidity_may_exceed_fresh_input_bit_limit(self):
        people = [dict(residents()[0], liquid_resources=F(1, 2**127-1),
                       moving_cost=F(1, 2**127+1))]
        report = self.run_game(people, horizon=2)
        self.assertTrue(any(F(n['liquid_resources']['resident_0']).denominator.bit_length() > 128 for n in report['nodes']))
        with self.assertRaisesRegex(ValueError, 'bit budget'):
            _bounded(F(1, 2**8192))
        people[0]['liquid_resources'] = 2**128
        with self.assertRaisesRegex(ValueError, 'bit budget'): self.run_game(people, horizon=0)


if __name__ == '__main__': unittest.main()
