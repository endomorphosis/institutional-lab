from fractions import Fraction as F
from itertools import product
import unittest
from certificate_bridge import linear_discounted_certificate, discounted_certificate

class LinearTailTests(unittest.TestCase):
    def test_exhaustive_short_tails(self):
        count=0
        for d in (F(0),F(1,2),F(2,3),F(9,10)):
            for H in (0,1,3,12):
                for A,B in ((F(0),F(1)),(F(3),F(2)),(F(1,3),F(2,7))):
                    bound=d**H*((A+B*H)/(1-d)+B*d/(1-d)**2)
                    gap=bound+F(1,13)
                    c=linear_discounted_certificate(gap,d,H,A,B)
                    self.assertTrue(c['status'].startswith('certified'))
                    p=c['lean_parameters']; a,b=p['a'],p['b']
                    self.assertLess(b*a**H*((b-a)*(p['A']+p['B']*H)+a*p['B']),
                                    p['g']*b**H*(b-a)**2)
                    for n in range(7):
                        for switches in product((0,1),repeat=n):
                            tail=sum((s*(A+B*(H+t))*d**(H+t) for t,s in enumerate(switches)),F(0))
                            self.assertGreater(gap-tail,0)
                            count+=1
        self.assertEqual(count,6096)

    def test_zero_slope_matches_fixed_width(self):
        for H in (0,1,12):
            a=linear_discounted_certificate(F(3,2),F(2,3),H,4,0)
            b=discounted_certificate(F(3,2),F(2,3),H,-2,2)
            self.assertEqual(a['tail_bound'],b['tail_bound'])
            self.assertEqual(a['status'].startswith('certified'),b['status'].startswith('certified'))

    def test_missing_or_invalid_contract(self):
        self.assertEqual(linear_discounted_certificate(5,F(1,2),12)['status'],'not_certified')
        for A,B in ((-1,0),(0,-1)):
            with self.assertRaises(ValueError): linear_discounted_certificate(1,F(1,2),1,A,B)
        with self.assertRaises(TypeError): linear_discounted_certificate(1,0.5,1,1,1)

    def test_h12_large_inventory_honestly_uncertified(self):
        c=linear_discounted_certificate(100,F(9,10),12,2000,20)
        self.assertEqual(c['status'],'not_certified')
        self.assertFalse(c['reward_contract_verified_against_simulator'])
        self.assertGreater(F(c['tail_bound']),100)

    def test_boundary_strictness(self):
        c=linear_discounted_certificate(4,F(1,2),0,1,1)
        self.assertEqual(c['tail_bound'],'4')
        self.assertEqual(c['status'],'not_certified')
        self.assertTrue(linear_discounted_certificate(F(41,10),F(1,2),0,1,1)['status'].startswith('certified'))

if __name__=='__main__': unittest.main()
