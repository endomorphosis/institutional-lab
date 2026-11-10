from copy import deepcopy
from fractions import Fraction as F
from itertools import permutations
import unittest

from institutional_lab.bilateral_policy_competition import evaluate_bilateral_competition as evaluate
from validation.bilateral_policy_competition.run_checks import residents, evaluate as examples


class BilateralPolicyCompetitionTests(unittest.TestCase):
    def report(self, people=None, **kwargs):
        args = dict(admission_slots=(1, 1), extraction_gains=(3, 3))
        args.update(kwargs)
        return evaluate(residents() if people is None else people, **args)

    def test_reciprocal_destinations_leave_two_strict_equilibria(self):
        report = self.report()
        self.assertEqual(report['pure_nash_profiles'], ['RR', 'XX'])
        self.assertEqual(report['strict_pure_nash_profiles'], ['RR', 'XX'])
        self.assertEqual({p: x['owner_payoffs'] for p, x in report['outcomes'].items()},
                         {'RR': ['4', '4'], 'RX': ['5', '3'], 'XR': ['3', '5'], 'XX': ['7', '7']})
        self.assertEqual(report['outcomes']['XR']['admitted_to'], [[], ['resident_0']])
        self.assertEqual(report['outcomes']['XX']['admitted_to'], [[], []])
        self.assertEqual(report['outcomes']['RR']['resident_net_utilities'], {'resident_0': '4', 'resident_1': '4'})
        self.assertEqual(report['outcomes']['XX']['resident_net_utilities'], {'resident_0': '0', 'resident_1': '0'})

    def test_acquisition_value_and_admission_change_incentives(self):
        self.assertEqual(self.report(residents(4))['pure_nash_profiles'], ['RR'])
        self.assertEqual(self.report(admission_slots=(0, 0))['strict_pure_nash_profiles'], ['XX'])
        self.assertEqual(self.report(policy_biases=(4, 4))['pure_nash_profiles'], ['XX'])
        for key, value in [('liquid_resources', 0), ('departure_allowed', False), ('admissible', False)]:
            people = residents()
            for row in people:
                row[key] = value
            report = self.report(people)
            self.assertEqual(report['pure_nash_profiles'], ['XX'])
            self.assertEqual(report['outcomes']['RX']['wants_to_move_to'][0], ['resident_1'])
            self.assertEqual(report['outcomes']['RX']['eligible_to_move_to'][0], [])

    def test_tie_stays_and_liquidity_equality_moves(self):
        people = residents()
        people[0]['moving_cost'] = 4
        people[0]['liquid_resources'] = 4
        self.assertEqual(self.report(people)['outcomes']['XR']['wants_to_move_to'], [[], []])
        self.assertEqual(self.report()['outcomes']['XR']['admitted_to'], [[], ['resident_0']])

    def test_signed_pv_and_deviation_decomposition(self):
        people = residents(-2)
        people[0]['owner_net_pv'] = (-4, -2)
        alpha = (F(2, 3), F(1, 3))
        report = self.report(people, exposures=alpha, policy_biases=(-1, F(5, 2)))
        for profile, row in report['outcomes'].items():
            for i in (0, 1):
                self.assertEqual(F(row['retained_owner_pv'][i])+F(row['lost_owner_pv'][i]), F(report['baseline_owner_pv'][i]))
                self.assertEqual(F(row['future_owner_pv'][i]), F(row['retained_owner_pv'][i])+F(row['incoming_owner_pv'][i]))
                self.assertEqual(F(row['owner_payoffs'][i]), alpha[i]*(F(row['future_owner_pv'][i])+F(row['immediate_extraction_gains'][i]))+F(row['private_policy_increments'][i]))
                deviation = row['unilateral_deviations'][i]
                parts = ['retained_pv_change', 'incoming_pv_change', 'extraction_gain_change']
                self.assertEqual(F(deviation['payoff_gain']), alpha[i]*sum(F(deviation[k]) for k in parts)+F(deviation['private_bias_change']))
                self.assertEqual(F(deviation['payoff_gain']), F(report['outcomes'][deviation['alternative']]['owner_payoffs'][i])-F(row['owner_payoffs'][i]))

    def test_priority_and_gross_quotas_with_two_way_movement(self):
        people = []
        for i in range(4):
            row = deepcopy(residents()[i % 2])
            row.update(id='p'+str(i), origin=i//2, priority=3-i)
            row['utility'] = ((0, 0), (5, 5)) if row['origin'] == 0 else ((5, 5), (0, 0))
            people.append(row)
        report = self.report(people, admission_slots=(1, 0))
        row = report['outcomes']['RR']
        self.assertEqual(row['eligible_to_move_to'], [['p3', 'p2'], ['p1', 'p0']])
        self.assertEqual(row['admitted_to'], [['p3'], []])
        self.assertEqual(row['rejected_eligible_to'], [['p2'], ['p1', 'p0']])
        self.assertEqual(row['final_population'], [3, 1])
        for ordering in permutations(people):
            self.assertEqual(self.report(list(ordering), admission_slots=(1, 0)), report)
        self.assertEqual(people[0]['origin'], 0)

    def test_exposure_and_ties(self):
        report = self.report(exposures=(0, 0))
        self.assertEqual(report['pure_nash_profiles'], ['RR', 'RX', 'XR', 'XX'])
        self.assertEqual(report['strict_pure_nash_profiles'], [])
        for x in report['outcomes'].values():
            self.assertEqual(x['owner_payoffs'], ['0', '0'])
        self.assertEqual(self.report(exposures=(0, 0), policy_biases=(1, -1))['pure_nash_profiles'], ['XR'])
        self.assertEqual(self.report(exposures=(F(1, 2), F(1, 2)))['pure_nash_profiles'], ['RR', 'XX'])

    def test_no_pure_equilibrium_stays_unresolved(self):
        people = residents()
        people[0]['owner_net_pv'] = (4, 4)
        people[1]['owner_net_pv'] = (1, 1)
        report = self.report(people)
        self.assertEqual(report['pure_nash_profiles'], [])
        self.assertEqual(report['strict_pure_nash_profiles'], [])
        self.assertEqual({p: x['owner_payoffs'] for p, x in report['outcomes'].items()},
                         {'RR': ['4', '1'], 'RX': ['5', '3'], 'XR': ['3', '5'], 'XX': ['7', '4']})
        self.assertTrue(all(any(F(d['payoff_gain']) > 0 for d in x['unilateral_deviations'])
                            for x in report['outcomes'].values()))
        self.assertNotIn('selected_profile', report)

    def test_inputs_unmodified_and_report_detached(self):
        people = residents()
        before = deepcopy(people)
        result = self.report(people)
        self.assertEqual(people, before)
        result['inputs']['residents'][0]['utility'][0][0] = '999'
        self.assertEqual(people, before)

    def test_exact_resource_limits(self):
        people = residents()
        for row in people:
            row['owner_net_pv'] = (F(2**127-1, 2**126-1), F(1, 2**127-1))
        self.report(people)
        people[0]['owner_net_pv'] = (2**128, 1)
        with self.assertRaisesRegex(ValueError, 'bit budget'):
            self.report(people)

    def test_invalid_top_level_inputs(self):
        for people in (None, [], residents()[:1], residents()*9, iter(residents())):
            with self.assertRaises(ValueError):
                evaluate(people, admission_slots=(1, 1), extraction_gains=(3, 3))
        for key, values in {
            'admission_slots': [None, (), (1,), (True, 1), (1.0, 1), (-1, 1), (17, 1)],
            'extraction_gains': [None, (1,), (True, 1), (1.0, 1), (-1, 1), (F(1, 2**128), 1)],
            'exposures': [None, (1,), (True, 1), (F(3, 2), 1), (-1, 1)],
            'policy_biases': [None, (1,), (1.0, 1), (False, 1)],
        }.items():
            for value in values:
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    self.report(**{key: value})

    def test_invalid_resident_inputs(self):
        cases = [('id', ''), ('id', 'resident_1'), ('id', 'é'), ('id', '../x'), ('id', 'x'*65),
                 ('origin', True), ('origin', 2), ('origin', 1),
                 ('priority', True), ('priority', 1), ('priority', -1), ('priority', 1000001),
                 ('departure_allowed', 1), ('admissible', None),
                 ('utility', None), ('utility', ((1, 2), (4, 0))), ('utility', ((1,), (4, 0))),
                 ('utility', ((True, 0), (4, 0))), ('owner_net_pv', (1,)),
                 ('owner_net_pv', (1, float('nan'))), ('moving_cost', -1),
                 ('liquid_resources', -1), ('moving_cost', False)]
        for key, value in cases:
            people = residents()
            people[0][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                self.report(people)
        for alteration in ('extra', 'missing'):
            people = residents()
            if alteration == 'extra':
                people[0]['unexpected'] = 1
            else:
                people[0].pop('moving_cost')
            with self.assertRaises(ValueError):
                self.report(people)


if __name__ == '__main__':
    unittest.main()
