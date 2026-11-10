from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations, product
import unittest

from institutional_lab.bilateral_policy_competition import evaluate_bilateral_competition
from institutional_lab.bilateral_resident_dynamics import simulate_bilateral_residents as simulate
from validation.bilateral_resident_dynamics.run_checks import residents, evaluate


class BilateralResidentDynamicsTests(unittest.TestCase):
    def run_path(self, people=None, **kwargs):
        arguments = dict(policies=('XR', 'RX', 'XR', 'RX'), admission_slots=(2, 2), extraction_gains=(3, 3))
        arguments.update(kwargs)
        return simulate(residents() if people is None else people, **arguments)

    def test_funds_and_locations_persist_and_returns_cost_again(self):
        small = self.run_path()
        rich = self.run_path(residents(4))
        self.assertEqual(small['cumulative_move_counts'], {'resident_0': 1, 'resident_1': 1})
        self.assertEqual(rich['cumulative_move_counts'], {'resident_0': 4, 'resident_1': 3})
        self.assertEqual(small['history'][1]['unaffordable_to'], [['resident_0'], []])
        self.assertEqual(small['remaining_liquid_resources'], {'resident_0': '0', 'resident_1': '0'})
        self.assertEqual(rich['remaining_liquid_resources'], {'resident_0': '0', 'resident_1': '1'})
        self.assertEqual(rich['cumulative_resident_net_utilities'], {'resident_0': '12', 'resident_1': '13'})
        self.assertEqual(rich['history'][0]['final_population'], [0, 2])
        self.assertEqual(rich['history'][1]['final_population'], [2, 0])

    def test_order_changes_destinations_with_same_policy_multiset_and_terminal_policy(self):
        scenarios = evaluate()['scenarios']
        first, second = scenarios['first_path'], scenarios['reordered_path']
        self.assertEqual(sorted(first['inputs']['policies']), sorted(second['inputs']['policies']))
        self.assertEqual(first['inputs']['policies'][-1], second['inputs']['policies'][-1])
        self.assertEqual(first['final_jurisdiction'], {'resident_0': 0, 'resident_1': 1})
        self.assertEqual(second['final_jurisdiction'], {'resident_0': 1, 'resident_1': 0})
        self.assertEqual(first['history'][1]['rejected_eligible_to'], [['resident_1'], []])
        self.assertEqual(first['history'][1]['resident_moving_costs']['resident_1'], '0')

    def test_one_period_numeric_compatibility_not_PV_reinterpretation(self):
        for funds, quota, exposure, bias in product((0, 1, 2), ((0, 0), (1, 1), (2, 0)),
                                                  ((0, 1), (F(1, 2), 1)), ((0, 0), (-1, 2))):
            people = residents(funds)
            legacy = [dict(r) for r in people]
            for row in legacy:
                row['owner_net_pv'] = row.pop('owner_net_receipts')
            static = evaluate_bilateral_competition(legacy, admission_slots=quota,
                extraction_gains=(3, 3), exposures=exposure, policy_biases=bias)
            for policy, reference in static['outcomes'].items():
                result = self.run_path(people, policies=(policy,), admission_slots=quota,
                    exposures=exposure, policy_biases=bias)['history'][0]
                for key in ('wants_to_move_to', 'eligible_to_move_to', 'admitted_to', 'rejected_eligible_to',
                            'unused_admission_slots', 'final_jurisdiction', 'final_population',
                            'resident_net_utilities', 'immediate_extraction_gains',
                            'private_policy_increments', 'owner_payoffs'):
                    self.assertEqual(result[key], reference[key])
                self.assertEqual(result['owner_net_receipts'], reference['future_owner_pv'])

    def test_all_short_paths_preserve_person_and_owner_accounts(self):
        people = residents(F(5, 2))
        for policy in product(('RR', 'RX', 'XR', 'XX'), repeat=3):
            report = self.run_path(people, policies=policy, owner_discounts=(F(1, 2), F(2, 3)))
            previous = {r['id']: r['origin'] for r in people}
            totals = [F(0), F(0)]
            for t, step in enumerate(report['history']):
                self.assertEqual(step['locations_before'], previous)
                self.assertEqual(sum(step['final_population']), len(people))
                for r in people:
                    label = r['id']
                    self.assertEqual(F(step['remaining_liquid_resources'][label])+F(step['cumulative_moving_costs'][label]), r['liquid_resources'])
                    self.assertGreaterEqual(F(step['remaining_liquid_resources'][label]), 0)
                    self.assertEqual(F(step['cumulative_moving_costs'][label]), step['cumulative_move_counts'][label]*r['moving_cost'])
                for i, delta in enumerate((F(1, 2), F(2, 3))):
                    self.assertEqual(F(step['owner_discount_factors'][i]), delta**t)
                    totals[i] += delta**t*F(step['owner_payoffs'][i])
                    self.assertEqual(F(step['cumulative_discounted_owner_payoffs'][i]), totals[i])
                previous = step['final_jurisdiction']
            self.assertEqual(report['final_jurisdiction'], previous)

    def test_split_path_carries_location_funds_and_discount_origin(self):
        policy = ('XR', 'RX', 'XR', 'RX')
        people = residents(4)
        whole = self.run_path(people, owner_discounts=(F(1, 2), 0))
        for split in range(5):
            prefix = self.run_path(people, policies=policy[:split], owner_discounts=(F(1, 2), 0))
            carry = [dict(r, origin=prefix['final_jurisdiction'][r['id']],
                          liquid_resources=F(prefix['remaining_liquid_resources'][r['id']])) for r in people]
            suffix = self.run_path(carry, policies=policy[split:], owner_discounts=(F(1, 2), 0))
            self.assertEqual(whole['final_jurisdiction'], suffix['final_jurisdiction'])
            self.assertEqual(whole['remaining_liquid_resources'], suffix['remaining_liquid_resources'])
            for i, delta in enumerate((F(1, 2), 0)):
                self.assertEqual(F(whole['cumulative_discounted_owner_payoffs'][i]),
                    F(prefix['cumulative_discounted_owner_payoffs'][i])+delta**split*F(suffix['cumulative_discounted_owner_payoffs'][i]))
            for label in whole['cumulative_move_counts']:
                for key in ('cumulative_move_counts', 'cumulative_moving_costs', 'cumulative_resident_net_utilities'):
                    self.assertEqual(F(whole[key][label]), F(prefix[key][label])+F(suffix[key][label]))

    def test_signed_receipts_discount_and_separate_bias(self):
        x = evaluate()['scenarios']['signed_receipts_and_discount']
        self.assertEqual(x['cumulative_owner_payoffs'], ['-3', '4'])
        self.assertEqual(x['cumulative_discounted_owner_payoffs'], ['-5/8', '0'])
        self.assertEqual(x['history'][0]['owner_discount_factors'], ['1', '1'])
        self.assertEqual(x['history'][1]['owner_discount_factors'], ['1/2', '0'])

    def test_zero_cost_ties_closed_borders_and_overlapping_blocks(self):
        people = [dict(r, moving_cost=0, liquid_resources=0) for r in residents()]
        self.assertEqual(self.run_path(people)['cumulative_move_counts'], {'resident_0': 4, 'resident_1': 3})
        self.assertEqual(self.run_path(people, policies=('RR',))['cumulative_move_counts'], {'resident_0': 0, 'resident_1': 0})
        closed = self.run_path(admission_slots=(0, 0))
        self.assertEqual(closed['cumulative_move_counts'], {'resident_0': 0, 'resident_1': 0})
        people[0].update(moving_cost=1, departure_allowed=False, admissible=False)
        first = self.run_path(people)['history'][0]
        for key in ('unaffordable_to', 'departure_blocked_to', 'admission_blocked_to'):
            self.assertEqual(first[key], [[], ['resident_0']])
        self.assertEqual(first['eligible_to_move_to'], [[], []])

    def test_empty_initial_jurisdiction_and_zero_horizon(self):
        report = self.run_path(residents()[:1], policies=())
        self.assertEqual(report['history'], [])
        self.assertEqual(report['final_population'], [1, 0])
        self.assertEqual(report['cumulative_owner_payoffs'], ['0', '0'])
        self.assertEqual(report['remaining_liquid_resources'], {'resident_0': '1'})
        self.assertEqual(self.run_path(residents()[:1])['final_population'], [0, 1])

    def test_simultaneous_two_way_moves_and_gross_quotas(self):
        people = [dict(r, utility=((0, 0), (5, 5)) if r['origin'] == 0 else ((5, 5), (0, 0))) for r in residents()]
        both = self.run_path(people, policies=('RR',), admission_slots=(1, 1))['history'][0]
        self.assertEqual(both['admitted_to'], [['resident_1'], ['resident_0']])
        one = self.run_path(people, policies=('RR',), admission_slots=(1, 0))['history'][0]
        self.assertEqual(one['admitted_to'], [['resident_1'], []])
        self.assertEqual(one['final_population'], [2, 0])

    def test_input_order_snapshot_detachment_and_no_mutation(self):
        people = residents(4)
        before = deepcopy(people)
        report = self.run_path(people)
        for ordering in permutations(people):
            self.assertEqual(self.run_path(list(ordering)), report)
        self.assertEqual(people, before)
        report['history'][0]['remaining_liquid_resources']['resident_0'] = '999'
        self.assertEqual(report['history'][1]['liquid_resources_before']['resident_0'], '3')
        self.assertEqual(report['remaining_liquid_resources']['resident_0'], '0')
        report['inputs']['residents'][0]['utility'][0][0] = '999'
        self.assertEqual(people, before)

    def test_invalid_inputs_and_never_accept_capital_PV(self):
        for people in (None, [], residents()*9, iter(residents())):
            with self.assertRaises(ValueError):
                simulate(people, policies=(), admission_slots=(1, 1), extraction_gains=(3, 3))
        for key, values in {
            'policies': [None, 'RR', ('HH',), (1,), ('rr',), ('RR',)*65, iter(('RR',))],
            'admission_slots': [None, (), (True, 1), (1.0, 1), (-1, 1), (17, 1)],
            'extraction_gains': [None, (1,), (True, 1), (1.0, 1), (-1, 1)],
            'exposures': [None, (1,), (True, 1), (F(3, 2), 1), (-1, 1)],
            'policy_biases': [None, (1,), (1.0, 1), (False, 1)],
            'owner_discounts': [None, (1,), (True, 1), (1.0, 1), (-1, 1), (2, 1)],
        }.items():
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    self.run_path(**{key: value})
        legacy = residents()
        legacy[0]['owner_net_pv'] = legacy[0].pop('owner_net_receipts')
        with self.assertRaisesRegex(ValueError, 'receipts, not PV'): self.run_path(legacy)

    def test_invalid_resident_fields(self):
        cases = [('id', ''), ('id', 'resident_1'), ('id', 'é'), ('id', '../x'), ('id', 'x'*65),
                 ('origin', True), ('origin', 2), ('priority', True), ('priority', 1),
                 ('priority', -1), ('priority', 1000001), ('departure_allowed', 1), ('admissible', None),
                 ('utility', None), ('utility', ((1, 2), (4, 0))), ('utility', ((1,), (4, 0))),
                 ('utility', ((True, 0), (4, 0))), ('owner_net_receipts', (1,)),
                 ('owner_net_receipts', (1, float('nan'))), ('moving_cost', -1),
                 ('liquid_resources', -1), ('moving_cost', False), ('moving_cost', 2**128)]
        for key, value in cases:
            people = residents()
            people[0][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError): self.run_path(people)
        for alteration in ('extra', 'missing'):
            people = residents()
            if alteration == 'extra': people[0]['extra'] = 1
            else: people[0].pop('moving_cost')
            with self.assertRaises(ValueError): self.run_path(people)

    def test_bounds_at_zero_horizon_and_computed_arithmetic_budget(self):
        people = residents()
        people[0]['owner_net_receipts'] = (F(2**127-1, 2**126-1), F(1, 2**127-1))
        self.run_path(people, policies=())
        people[0]['owner_net_receipts'] = (2**128, 0)
        with self.assertRaisesRegex(ValueError, 'bit budget'): self.run_path(people, policies=())
        self.run_path(policies=('RR',)*64)
        people = residents()
        for i, r in enumerate(people):
            r['origin'] = 0
            r['owner_net_receipts'] = (F(1, 2**127-1-2*i), 0)
        with self.assertRaisesRegex(ValueError, 'bit budget'):
            self.run_path(people, policies=('RR',)*64, owner_discounts=(F(1, 2**127-5), 1))


if __name__ == '__main__': unittest.main()
