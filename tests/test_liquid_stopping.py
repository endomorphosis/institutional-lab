from fractions import Fraction as F
from itertools import product
import unittest
from institutional_lab.liquid_stopping import solve,evaluate

P=((F(4,5),F(1,10),F(1,10)),(F(1,5),F(3,5),F(1,5)),(F(1,10),F(1,5),F(7,10)))
R=(6,1,2)


class LiquidTests(unittest.TestCase):
    def test_unfunded_and_zero_cost(self):
        fitted=solve(P,R,2,3,0)
        self.assertEqual(fitted['values'],(3,3,3))
        outcomes=evaluate((P,)*3,R,2,3,0,fitted['policy'])
        for row in outcomes:
            self.assertEqual(row['value'],3);self.assertEqual(row['regret'],0)
            self.assertEqual(row['unfunded_extraction_mass_by_time'],[1,0,0])
            self.assertEqual(row['discounted_cost'],0)
        self.assertEqual(solve(P,R,0,3,0)['values'],solve(P,R,0,3,None)['values'])

    def test_upfront_cost_and_cash_branch(self):
        identity=((1,0,0),(0,1,0),(0,0,1))
        fitted=solve(identity,R,2,0,2,horizon=2,discount=F(1,2))
        # E: -2 + .5*(6 + (-2+.5*6)) =1.5; U/N optimally stop.
        self.assertEqual(fitted['values'],(F(3,2),0,0))
        result=evaluate((identity,)*2,R,2,0,2,fitted['policy'],discount=F(1,2))
        self.assertEqual(result[0]['discounted_cost'],3)
        self.assertEqual(result[0]['discounted_gross_receipts'],F(9,2))

    def test_nominal_matches_feasible_policy_enumeration(self):
        fitted=solve(P,R,2,2,2,horizon=2)
        best=[F(0)]*3
        for actions in product(('retain','extract'),repeat=6):
            if actions[4]=='retain':continue  # U bank after first retained receipt is1.
            policy=[dict(remaining=2,state=s,bank=2,action=actions[s]) for s in range(3)]
            policy += [dict(remaining=1,state=s,bank=R[s],action=actions[3+s]) for s in range(3)]
            result=evaluate((P,P),R,2,2,2,policy)
            best=[max(v,r['value']) for v,r in zip(best,result)]
        self.assertEqual(tuple(best),fitted['values'])

    def test_bank_monotonicity_and_unlimited(self):
        values=[solve(P,R,2,3,b,horizon=3,radius=F(1,10))['values'] for b in (0,2,6,None)]
        self.assertTrue(all(a<=b for left,right in zip(values,values[1:]) for a,b in zip(left,right)))
        # Six units finance all three upfront costs even if future receipts are zero.
        self.assertEqual(values[-2],values[-1])

    def test_invalid_or_unfunded_policy(self):
        for bank in (-1,True,13):
            with self.assertRaises(ValueError):solve(P,R,2,3,bank)
        for kwargs in ({'horizon':0},{'radius':2},{'discount':1.1}):
            with self.assertRaises(ValueError):solve(P,R,2,3,2,**kwargs)
        bad=[dict(remaining=1,state=s,bank=0,action='retain') for s in range(3)]
        with self.assertRaises(ValueError):evaluate((P,),R,2,3,0,bad)
        with self.assertRaises(ValueError):evaluate((P,),R,2,3,2,[])
