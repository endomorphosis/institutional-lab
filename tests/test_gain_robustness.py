from fractions import Fraction as F
import random
import unittest
from institutional_lab.gain_robustness import analyze


def case(a,b,v,w=1):return dict(first_prediction=a,second_prediction=b,observed_value=v,weight=w)
def direct(rows,g):return sum(F(r['weight'])*((F(r['observed_value']) if g<=r['second_prediction'] else g)-(F(r['observed_value']) if g<=r['first_prediction'] else g)) for r in rows)


class GainTests(unittest.TestCase):
    def test_jump_ties_and_unattained_bounds(self):
        r=analyze([case(2,4,3)])
        self.assertEqual(r['infimum'],dict(gain=F(4),difference=F(-1),side='at',attained=True))
        self.assertEqual(r['supremum'],dict(gain=F(2),difference=F(1),side='from_above',attained=False))
        self.assertEqual(r['uniform_gain_mean_difference'],0)
        reverse=analyze([case(4,2,3)])
        self.assertFalse(reverse['infimum']['attained']);self.assertEqual(reverse['infimum']['difference'],-1)
        self.assertTrue(reverse['supremum']['attained']);self.assertEqual(reverse['supremum']['difference'],1)

    def test_flat_ties_endpoints_and_zero_weight(self):
        for rows in ([case(0,0,3)],[case(6,6,3)],[case(2,4,3,F(0)),case(1,1,2,F(1))]):
            r=analyze(rows)
            self.assertEqual(r['infimum']['difference'],0);self.assertEqual(r['supremum']['difference'],0)
            self.assertTrue(r['infimum']['attained']);self.assertTrue(r['supremum']['attained'])
        r=analyze([case(0,6,3)])
        self.assertEqual(r['supremum']['difference'],3);self.assertFalse(r['supremum']['attained'])
        self.assertEqual(r['infimum']['difference'],-3);self.assertTrue(r['infimum']['attained'])

    def test_random_piecewise_against_direct_payoffs_and_integral(self):
        rng=random.Random(723)
        for _ in range(30):
            n=rng.randrange(1,7);rows=[case(F(rng.randrange(13),2),F(rng.randrange(13),2),F(rng.randrange(13),2),F(1,n)) for _ in range(n)]
            r=analyze(rows)
            for p in r['breakpoint_values']:self.assertEqual(p['difference'],direct(rows,p['gain']))
            for interval in r['open_intervals']:
                for weight in (F(1,4),F(1,2),F(3,4)):
                    gain=interval['lower']*(1-weight)+interval['upper']*weight
                    value=direct(rows,gain)
                    self.assertEqual(value,interval['slope']*gain+interval['intercept'])
                    self.assertLessEqual(r['infimum']['difference'],value);self.assertGreaterEqual(r['supremum']['difference'],value)
            exact=sum(F(row['weight'])*((row['first_prediction']-row['observed_value'])**2-(row['second_prediction']-row['observed_value'])**2)/12 for row in rows)
            self.assertEqual(r['uniform_gain_mean_difference'],exact)

    def test_invalid(self):
        for rows in ([],[case(True,1,2)],[case(1.,1,2)],[case(7,1,2)],[case(1,1,2,F(1,2))],[case(1,1,2,-1)]):
            with self.assertRaises(ValueError):analyze(rows)
        with self.assertRaises(ValueError):analyze([case(0,0,0)],gain_cap=0)
