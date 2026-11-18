from fractions import Fraction as F
from itertools import product
import unittest
from institutional_lab.stopping_exit import solve,evaluate_policy
from institutional_lab.stopping_occupancy import audit

P=((F(4,5),F(1,10),F(1,10)),(F(1,5),F(3,5),F(1,5)),(F(1,10),F(1,5),F(7,10)))


class SignedStoppingTests(unittest.TestCase):
    def test_signed_nominal_matches_all_policies(self):
        receipts=(3,-2,-1);gain=2
        fitted=solve(P,receipts,gain,horizon=3);best=[F(0)]*3
        for cells in product(('retain','extract'),repeat=9):
            policy=tuple(cells[i:i+3] for i in range(0,9,3))
            values=evaluate_policy((P,)*3,receipts,gain,policy)['values']
            best=[max(a,b) for a,b in zip(best,values)]
        self.assertEqual(tuple(best),fitted['values'])

    def test_negative_receipts_and_zero_gain(self):
        r=solve(P,(-1,-2,-3),0,horizon=3,radius=F(1,10))
        self.assertEqual(r['values'],(0,0,0))
        self.assertTrue(all(layer['actions']==('extract',)*3 for layer in r['layers']))
        forced=audit((P,)*3,(-1,-2,-3),0,(('retain',)*3,)*3,(1,0,0))
        self.assertLess(forced['value'],0)
        self.assertEqual(forced['regret'],-forced['value'])

    def test_signed_rectangular_witness_and_cost_monotonic_planning(self):
        values=[]
        for cost in range(4):
            receipts=tuple(r-cost for r in (6,1,2))
            fitted=solve(P,receipts,2,horizon=3,radius=F(1,5))
            path=tuple(layer['minimizing_rows'] for layer in reversed(fitted['layers']))
            policy=tuple(layer['actions'] for layer in fitted['layers'])
            self.assertEqual(evaluate_policy(path,receipts,2,policy)['values'],fitted['values'])
            values.append(fitted['values'])
        self.assertTrue(all(a>=b for left,right in zip(values,values[1:]) for a,b in zip(left,right)))

    def test_operating_cost_timing(self):
        identity=((1,0,0),(0,1,0),(0,0,1));discount=F(1,2)
        retain=(('retain',)*3,)*2
        gross=audit((identity,)*2,(6,1,2),3,retain,(1,0,0),discount=discount)
        net=audit((identity,)*2,(4,-1,0),3,retain,(1,0,0),discount=discount)
        self.assertEqual(gross['discounted_receipts']-net['discounted_receipts'],2*(discount+discount**2))
        extract=audit((identity,)*2,(4,-1,0),3,(('extract',)*3,)*2,(1,0,0),discount=discount)
        self.assertEqual(extract['discounted_receipts'],0);self.assertEqual(extract['value'],3)
