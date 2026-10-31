from fractions import Fraction as F
from itertools import product
import unittest
from certificate_bridge import discounted_certificate, finite_regret, observed_bounds_hold

class ExactBridgeTests(unittest.TestCase):
    def test_discounted_certificates_exhaustive_short_continuations(self):
        cases = 0
        for delta in (F(0), F(1,2), F(2,3), F(9,10)):
            for H in (0,1,3):
                bound = 3*delta**H/(1-delta)
                gap = bound + F(1,7)
                c = discounted_certificate(gap, delta, H, -1, 2)
                self.assertTrue(c['status'].startswith('certified'))
                p=c['lean_parameters']
                self.assertLess(p['q']*p['b']*p['cap']*p['a']**H,
                                p['g']*p['b']**H*(p['b']-p['a']))
                for n in range(7):
                    for rewards in product((0,3), repeat=n):
                        adverse_tail=sum((r*delta**(H+t) for t,r in enumerate(rewards)),F(0))
                        self.assertGreater(gap-adverse_tail,0)
                        cases += 1
        self.assertEqual(cases,1524)

    def test_equal_bound_not_strict_certificate(self):
        self.assertEqual(discounted_certificate(2,F(1,2),0,0,1)['status'],'not_certified')

    def test_missing_bound_rejected(self):
        self.assertEqual(discounted_certificate(100,F(1,2),10)['status'],'not_certified')

    def test_float_rejected(self):
        with self.assertRaises(TypeError): discounted_certificate(1,0.5,2,0,1)

    def test_invalid_inputs(self):
        for d in (-1,1,2):
            with self.assertRaises(ValueError): discounted_certificate(1,d,2,0,1)
        with self.assertRaises(ValueError): discounted_certificate(1,F(1,2),-1,0,1)
        with self.assertRaises(ValueError): discounted_certificate(1,F(1,2),1,2,1)

    def test_regret_and_incomplete_screen(self):
        self.assertEqual(finite_regret(4,[1,4,3]),0)
        self.assertEqual(finite_regret(4,[1,4,3,5]),1)
        self.assertEqual(finite_regret(F(1,3),[F(1,2)]),F(1,6))

    def test_finite_trace_is_not_universal_contract(self):
        self.assertTrue(observed_bounds_hold([1,2],0,2))
        self.assertFalse(observed_bounds_hold([1,2,3],0,2))
        c=discounted_certificate(4,F(1,2),1,0,2)
        self.assertFalse(c['reward_contract_verified_against_simulator'])

if __name__=='__main__': unittest.main()
