from fractions import Fraction as F
from itertools import permutations
import unittest
from institutional_lab.robust_exit_decision import value_bounds,decision


class RobustDecisionTests(unittest.TestCase):
    def test_exhaustive_small_simplexes(self):
        rows=[(F(a,5),F(b,5),F(5-a-b,5)) for a in range(6) for b in range(6-a)]
        for p in rows:
            for radius in (F(0),F(1,5),F(3,5),F(1)):
                feasible=[q for q in rows if sum(abs(a-b) for a,b in zip(p,q))/2<=radius]
                for receipts in permutations((0,2,5)):
                    b=value_bounds(p,receipts,radius)
                    values=[sum(a*r for a,r in zip(q,receipts)) for q in feasible]
                    self.assertEqual((b['lower'],b['upper']),(min(values),max(values)))
                    for side in ('lower','upper'):
                        witness=b[side+'_witness']
                        self.assertEqual(sum(witness),1);self.assertGreaterEqual(min(witness),0)
                        self.assertLessEqual(sum(abs(a-c) for a,c in zip(p,witness))/2,radius)
                        self.assertEqual(sum(a*r for a,r in zip(witness,receipts)),b[side])

    def test_ties_and_minimax(self):
        self.assertEqual(decision(2,4,3)['action'],'retain')
        self.assertEqual(decision(2,4,2)['consensus'],'retain')
        self.assertEqual(decision(2,4,4)['consensus'],'ambiguous')
        self.assertEqual(decision(2,4,5)['consensus'],'extract')
        for low in range(-2,3):
            for high in range(low,5):
                for g in range(-3,7):
                    d=decision(low,high,g)
                    regrets={'retain':max(max(v,g)-v for v in (low,high)),
                             'extract':max(max(v,g)-g for v in (low,high))}
                    self.assertEqual(d['worst_regret'],min(regrets.values()))
                    self.assertEqual(d['worst_regret'],regrets[d['action']])

    def test_degenerate_negative_receipts_and_invalid(self):
        self.assertEqual(value_bounds((1,0,0),(-2,-2,-2),1)['lower'],-2)
        self.assertEqual(value_bounds((1,),(-3,),1)['upper'],-3)
        for args in (((0,0),(1,2),0),((1,0),(1,),0),((1,0),(1,2),F(11,10)),
                     ((1,0),(1,2),.1),((True,0),(1,2),0),((1,0),(1,2),-1)):
            with self.assertRaises(ValueError):value_bounds(*args)
        with self.assertRaises(ValueError):decision(3,2,1)
