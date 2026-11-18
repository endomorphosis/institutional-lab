from fractions import Fraction as F
import random
import unittest
from institutional_lab.receipt_robustness import extrema


class ReceiptTests(unittest.TestCase):
    def test_convex_concave_interior(self):
        q=[[int(i==j) for j in range(3)] for i in range(3)]
        r=extrema(q);self.assertEqual(r['minimum']['value'],F(1,3));self.assertEqual(r['maximum']['value'],1)
        r=extrema([[-v for v in row] for row in q]);self.assertEqual(r['minimum']['value'],-1);self.assertEqual(r['maximum']['value'],-F(1,3))

    def test_singular_families_and_edges(self):
        for q,value in [([[0]*3 for _ in range(3)],0),([[2]*3 for _ in range(3)],2)]:
            r=extrema(q);self.assertEqual(r['minimum']['value'],value);self.assertEqual(r['maximum']['value'],value)
        q=[[1,-1,0],[-1,1,0],[0,0,0]]
        r=extrema(q);self.assertEqual(r['minimum']['value'],0);self.assertEqual(r['maximum']['value'],1)
        q=[[0,1,0],[1,0,0],[0,0,0]]
        r=extrema(q);self.assertEqual(r['maximum']['value'],F(1,2));self.assertEqual(r['maximum']['receipts'],(F(1,2),F(1,2),F(0)))

    def test_random_grid_and_witnesses(self):
        rng=random.Random(891)
        for _ in range(50):
            q=[[F(0)]*3 for _ in range(3)]
            for i in range(3):
                for j in range(i,3):q[i][j]=q[j][i]=F(rng.randrange(-9,10),rng.randrange(1,5))
            r=extrema(q)
            for key in ('minimum','maximum'):
                x=r[key]['receipts'];self.assertEqual(sum(x),1);self.assertGreaterEqual(min(x),0)
                self.assertEqual(r[key]['value'],sum(x[i]*q[i][j]*x[j] for i in range(3) for j in range(3)))
            for a in range(21):
                for b in range(21-a):
                    x=(F(a,20),F(b,20),F(20-a-b,20));v=sum(x[i]*q[i][j]*x[j] for i in range(3) for j in range(3))
                    self.assertLessEqual(r['minimum']['value'],v);self.assertGreaterEqual(r['maximum']['value'],v)

    def test_invalid(self):
        for q in ([],[[1]*3]*2,[[0,1,0],[0,0,0],[0,0,0]],[[True]*3]*3,[[1.]*3]*3):
            with self.assertRaises(ValueError):extrema(q)
