"""Exact contracts for private policy recommendations, not empirical tests."""
import copy
from fractions import Fraction as F
import unittest

from institutional_lab.policy_correlated_equilibria import (
    PROFILES, solve_correlated_policy_game, evaluate_bilateral_correlated_competition)
from institutional_lab.policy_mixed_equilibria import solve_two_policy_game
from validation.bilateral_policy_competition.run_checks import evaluate as pure_examples, residents


COORDINATION = {'RR': (4, 4), 'RX': (5, 3), 'XR': (3, 5), 'XX': (7, 7)}
CHICKEN = {'RR': (6, 6), 'RX': (2, 7), 'XR': (7, 2), 'XX': (0, 0)}


def points(report):
    return [tuple(F(v['profile_probabilities'][p]) for p in PROFILES) for v in report['vertices']]


class CorrelatedPolicyTests(unittest.TestCase):
    def test_reciprocal_complete_vertices(self):
        report = solve_correlated_policy_game(COORDINATION)
        self.assertEqual(points(report), [(0, 0, 0, 1), (F(4,9), F(2,9), F(2,9), F(1,9)),
            (F(4,7), 0, F(2,7), F(1,7)), (F(4,7), F(2,7), 0, F(1,7)), (1, 0, 0, 0)])
        self.assertTrue(report['has_continuum'])
        self.assertEqual(report['vertices'][2]['expected_owner_payoffs'], ['29/7', '33/7'])
        self.assertFalse(report['vertices'][2]['is_independent_distribution'])
        self.assertTrue(report['vertices'][1]['is_independent_distribution'])

    def test_matching_pennies_singleton(self):
        r = solve_correlated_policy_game({'RR': (1,-1), 'RX': (-1,1), 'XR': (-1,1), 'XX': (1,-1)})
        self.assertEqual(points(r), [(F(1,4),)*4])
        self.assertFalse(r['has_continuum'])
        self.assertEqual(r['vertices'][0]['expected_owner_payoffs'], ['0', '0'])

    def test_indifference_is_entire_simplex(self):
        r = solve_correlated_policy_game({p: (2,-3) for p in PROFILES})
        self.assertEqual(points(r), [(0,0,0,1), (0,0,1,0), (0,1,0,0), (1,0,0,0)])
        self.assertTrue(r['has_continuum'])
        self.assertEqual(r['owner_payoff_ranges'][0]['minimizing_vertex_indices'], [0,1,2,3])

    def test_strict_dominance(self):
        r = solve_correlated_policy_game({'RR': (0,0), 'RX': (0,1), 'XR': (1,0), 'XX': (1,1)})
        self.assertEqual(points(r), [(0,0,0,1)])
        self.assertFalse(r['has_continuum'])

    def test_chicken_genuine_correlation(self):
        r = solve_correlated_policy_game(CHICKEN)
        v = r['vertices'][points(r).index((F(1,2),F(1,4),F(1,4),0))]
        self.assertFalse(v['is_independent_distribution'])
        self.assertEqual(v['expected_owner_payoffs'], ['21/4','21/4'])
        self.assertEqual(v['obedience_slacks']['owner_0_obey_R'], '0')
        self.assertEqual(v['obedience_slacks']['owner_1_obey_R'], '0')

    def test_every_constraint_matches_conditional_obedience(self):
        r = solve_correlated_policy_game(CHICKEN)
        for v, weights in zip(r['vertices'], points(r)):
            self.assertEqual(sum(weights), 1)
            self.assertTrue(all(x >= 0 for x in weights))
            for owner in (0,1):
                for action in 'RX':
                    slack = F(0)
                    for p, weight in zip(PROFILES, weights):
                        if p[owner] == action:
                            q = list(p); q[owner] = 'X' if action == 'R' else 'R'
                            slack += weight*(CHICKEN[p][owner]-CHICKEN[''.join(q)][owner])
                    self.assertGreaterEqual(slack, 0)
                    self.assertEqual(F(v['obedience_slacks'][f'owner_{owner}_obey_{action}']), slack)
            for constraint in r['constraints']:
                slack = sum(F(constraint['coefficients'][p])*w for p,w in zip(PROFILES,weights))
                self.assertEqual(slack == 0, constraint['name'] in v['binding_constraints'])

    def test_zero_probability_recommendations_are_vacuous(self):
        r = solve_correlated_policy_game({'RR': (0,0), 'RX': (0,1), 'XR': (1,0), 'XX': (1,1)})
        v = r['vertices'][0]
        self.assertEqual(v['obedience_slacks']['owner_0_obey_R'], '0')
        self.assertEqual(v['obedience_slacks']['owner_1_obey_R'], '0')
        self.assertEqual(v['obedience_slacks']['owner_0_obey_X'], '1')

    def test_positive_affine_owner_transform(self):
        modified = {p: (F(2,3)*u-11, 7*v+5) for p,(u,v) in COORDINATION.items()}
        r = solve_correlated_policy_game(modified)
        self.assertEqual(points(r), points(solve_correlated_policy_game(COORDINATION)))
        self.assertEqual(r['owner_payoff_ranges'][0]['minimum'], '-25/3')
        self.assertEqual(r['owner_payoff_ranges'][1]['maximum'], '54')

    def test_ranges_are_attained_and_coordinatewise(self):
        r = solve_correlated_policy_game(CHICKEN)
        for owner in (0,1):
            values = [F(v['expected_owner_payoffs'][owner]) for v in r['vertices']]
            span = r['owner_payoff_ranges'][owner]
            self.assertEqual(F(span['minimum']), min(values))
            self.assertEqual(F(span['maximum']), max(values))
            self.assertEqual(span['minimizing_vertex_indices'], [i for i,v in enumerate(values) if v==min(values)])
            self.assertEqual(span['maximizing_vertex_indices'], [i for i,v in enumerate(values) if v==max(values)])
        self.assertNotEqual(r['owner_payoff_ranges'][0]['maximizing_vertex_indices'],
                            r['owner_payoff_ranges'][1]['maximizing_vertex_indices'])

    def test_nash_products_satisfy_all_obedience_constraints(self):
        for game in (COORDINATION, CHICKEN, {p: (0,0) for p in PROFILES}):
            ce = solve_correlated_policy_game(game)
            nash = solve_two_policy_game(game)
            for cell in nash['equilibrium_cells']:
                p,q = [(F(x['lower'])+F(x['upper']))/2 for x in cell['extraction_probability_intervals']]
                weights = ((1-p)*(1-q),(1-p)*q,p*(1-q),p*q)
                for c in ce['constraints']:
                    self.assertGreaterEqual(sum(F(c['coefficients'][k])*w for k,w in zip(PROFILES, weights)),0)

    def test_exact_rationals_order_and_immutability(self):
        source = {p: [F(u,11),F(v,13)] for p,(u,v) in reversed(list(COORDINATION.items()))}
        original = copy.deepcopy(source)
        r = solve_correlated_policy_game(source)
        self.assertEqual(source, original)
        self.assertEqual(r, solve_correlated_policy_game(dict(reversed(list(source.items())))))
        self.assertEqual(points(r), points(solve_correlated_policy_game(COORDINATION)))

    def test_rejects_malformed_payoffs(self):
        cases = [None, [], {}, dict(COORDINATION, extra=(1,2))]
        for bad in [True, 1.0, '1', None, [1], [1,2,3], {0:1,1:2}]:
            modified = dict(COORDINATION); modified['RR'] = bad
            cases.append(modified)
        for bad in [True,1.0,'1',None,object(),1 << 8192]:
            modified = dict(COORDINATION); modified['RR'] = (bad,0)
            cases.append(modified)
        for game in cases:
            with self.subTest(game=type(game)):
                with self.assertRaises(ValueError): solve_correlated_policy_game(game)

    def test_input_limit_and_intermediate_overflow(self):
        maximum = 1 << 8191
        r = solve_correlated_policy_game({p: (maximum,0) for p in PROFILES})
        self.assertEqual(len(r['vertices']), 4)
        game = {p: (0,0) for p in PROFILES}
        game['RR']=(maximum,0); game['XR']=(-maximum,0)
        with self.assertRaisesRegex(ValueError,'bit budget'): solve_correlated_policy_game(game)

    def test_bilateral_continuation_and_resident_ranges(self):
        source = residents(); original = copy.deepcopy(source)
        r = evaluate_bilateral_correlated_competition(source, admission_slots=(1,1), extraction_gains=(3,3))
        self.assertEqual(source, original)
        self.assertEqual(r['continuation'], pure_examples()['scenarios']['reciprocal_coordination'])
        for label, span in r['resident_expected_net_utility_ranges'].items():
            self.assertEqual((span['minimum'],span['maximum']),('0','4'))
            for index, v in enumerate(r['correlated_set']['vertices']):
                expected = sum(F(v['profile_probabilities'][p]) * F(r['continuation']['outcomes'][p]['resident_net_utilities'][label]) for p in PROFILES)
                self.assertEqual(F(r['vertex_resident_expected_net_utilities'][index][label]),expected)
        self.assertFalse(r['equilibrium_selected'])
        self.assertFalse(r['empirical_data_used'])


if __name__ == '__main__':
    unittest.main()
