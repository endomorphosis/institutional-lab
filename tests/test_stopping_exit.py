from fractions import Fraction as F
from itertools import product
import unittest
from institutional_lab.stopping_exit import solve,evaluate_policy

P=((F(4,5),F(1,10),F(1,10)),(F(1,5),F(3,5),F(1,5)),(F(1,10),F(1,5),F(7,10)))
R=(6,1,2)


class StoppingTests(unittest.TestCase):
    def test_one_step_and_zero_discount(self):
        result=solve(P,R,3,horizon=1)
        expected=tuple(F(19,20)*sum(p*r for p,r in zip(row,R)) for row in P)
        self.assertEqual(result['layers'][0]['continuation'],expected)
        self.assertEqual(result['values'],tuple(max(3,v) for v in expected))
        self.assertEqual(solve(P,R,3,horizon=3,discount=0)['values'],(3,3,3))
        self.assertEqual(solve(P,R,0,horizon=1,discount=0)['layers'][0]['actions'],('retain',)*3)

    def test_nominal_dynamic_program_matches_all_policies(self):
        fitted=solve(P,R,4,horizon=3,radius=0)
        best=[F(0)]*3
        for cells in product(('retain','extract'),repeat=9):
            policy=tuple(cells[i:i+3] for i in range(0,9,3))
            result=evaluate_policy((P,P,P),R,4,policy)
            for i,v in enumerate(result['values']):best[i]=max(best[i],v)
        self.assertEqual(tuple(best),fitted['values'])

    def test_chronology_and_terminal_receipts(self):
        swap=((0,1,0),(1,0,0),(0,0,1));identity=((1,0,0),(0,1,0),(0,0,1))
        # At time0 retain; at time1 extract in state U, retain otherwise.
        policy=(('retain','extract','retain'),('retain',)*3)
        result=evaluate_policy((swap,identity),(10,1,2),5,policy,discount=1)
        self.assertEqual(result['values'],(6,20,4))
        self.assertNotEqual(result['values'],evaluate_policy((identity,swap),(10,1,2),5,policy,discount=1)['values'])

    def test_rectangular_witness_attains_robust_value(self):
        for radius in (F(0),F(1,5),F(1)):
            fitted=solve(P,R,4,horizon=3,radius=radius)
            path=tuple(layer['minimizing_rows'] for layer in reversed(fitted['layers']))
            policy=tuple(layer['actions'] for layer in fitted['layers'])
            self.assertEqual(evaluate_policy(path,R,4,policy)['values'],fitted['values'])
            for layer in fitted['layers']:
                for p,q in zip(P,layer['minimizing_rows']):
                    self.assertLessEqual(sum(abs(a-b) for a,b in zip(p,q))/2,radius)
        values=[solve(P,R,4,horizon=3,radius=r)['values'] for r in (0,F(1,5),1)]
        self.assertTrue(all(a>=b for left,right in zip(values,values[1:]) for a,b in zip(left,right)))

    def test_invalid(self):
        for kwargs in ({'horizon':0},{'horizon':True},{'radius':.1},{'discount':2}):
            with self.assertRaises(ValueError):solve(P,R,3,**kwargs)
        with self.assertRaises(ValueError):solve(((1,0),(0,1)),R,3)
        with self.assertRaises(ValueError):evaluate_policy((P,),R,3,(('bad',)*3,))
