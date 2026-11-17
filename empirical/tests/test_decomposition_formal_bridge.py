"""Finite denominator-clearing checks, not formal refinement of Python."""
from fractions import Fraction as F
from itertools import product
from math import lcm
import unittest
from empirical.pums_mobility import decomposition as d, decomposition_order as o


def integer_terms(w0, w1, r0, r1):
    # Mirrors the polynomial definitions proved in DecompositionOrder.lean.
    return {'composition_first': (w1-w0)*r0,
            'composition_after_rate': (w1-w0)*r1,
            'rate_first': w0*(r1-r0), 'rate_after_composition': w1*(r1-r0),
            'interaction': (w1-w0)*(r1-r0), 'change': w1*r1-w0*r0,
            'doubled_composition': (w1-w0)*(r1+r0),
            'doubled_rate': (w1+w0)*(r1-r0)}


class DecompositionBridgeTests(unittest.TestCase):
    def test_denominator_clearing_and_identities(self):
        values = (F(0), F(1), F(1, 3), F(2, 7), F(-1, 5), F(6, 5))
        for rational in product(values, repeat=4):
            den = lcm(*(x.denominator for x in rational))
            numerators = tuple(int(x*den) for x in rational)
            exact, scaled = integer_terms(*rational), integer_terms(*numerators)
            self.assertEqual({k: F(v, den*den) for k, v in scaled.items()}, exact)
            self.assertEqual(scaled['composition_first']+scaled['rate_after_composition'], scaled['change'])
            self.assertEqual(scaled['rate_first']+scaled['composition_after_rate'], scaled['change'])
            self.assertEqual(scaled['composition_after_rate']-scaled['composition_first'], scaled['interaction'])
            self.assertEqual(scaled['rate_after_composition']-scaled['rate_first'], scaled['interaction'])
            self.assertEqual(scaled['doubled_composition'], scaled['composition_first']+scaled['composition_after_rate'])
            self.assertEqual(scaled['doubled_rate'], scaled['rate_first']+scaled['rate_after_composition'])
            self.assertEqual(scaled['doubled_composition']+scaled['doubled_rate'], 2*scaled['change'])

    def test_actual_fraction_outputs_match_integer_polynomials(self):
        symmetric = d.evaluate()['evaluation']
        order = o.audit(symmetric)
        for age, cell in symmetric['by_age'].items():
            vals = tuple(F(cell[k]['exact']) for k in ('prior_weight','target_weight','prior_rate','target_rate'))
            den = lcm(*(v.denominator for v in vals))
            terms = integer_terms(*(int(v*den) for v in vals))
            for key, value in order['by_age'][age].items():
                self.assertEqual(F(value['exact']), F(terms[key], den*den))
            self.assertEqual(F(cell['composition']['exact']), F(terms['doubled_composition'], 2*den*den))
            self.assertEqual(F(cell['within_age_rate']['exact']), F(terms['doubled_rate'], 2*den*den))
            self.assertEqual(F(cell['total_contribution']['exact']), F(terms['change'], den*den))

    def test_valid_two_cell_composition_sign_reversal(self):
        # Same positive common denominator (100); both weight pairs sum to it.
        terms = [integer_terms(20,30,80,10), integer_terms(80,70,20,40)]
        pooled = {key: sum(t[key] for t in terms) for key in terms[0]}
        self.assertEqual(pooled['composition_first'], 600)
        self.assertEqual(pooled['composition_after_rate'], -300)
        self.assertEqual(pooled['change'], -100)
        self.assertEqual(pooled['interaction'], -900)
        self.assertEqual(pooled['doubled_composition'], 300)
