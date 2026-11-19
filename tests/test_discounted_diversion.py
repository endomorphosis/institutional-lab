import json
from fractions import Fraction as F
from pathlib import Path
import unittest
from institutional_lab.discounted_diversion import evaluate,polynomial_value,positivity_certificate
ROOT=Path(__file__).resolve().parents[1]

class DiscountedDiversionTests(unittest.TestCase):
    def test_exact_polynomial_and_rejection(self):
        self.assertEqual(polynomial_value([1,-1,-1,1,1,-1,0],F(1,2)),F(13,32))
        self.assertEqual(polynomial_value([1,-1,-1,1,1,-1,0],F(9,10)),F(8461,100000))
        self.assertEqual(polynomial_value([1,-1,-1],F(9,10)),F(-71,100))
        for x in (0.5,F(-1),F(2)):
            with self.assertRaises(ValueError):polynomial_value([1],x)
        with self.assertRaises(ValueError):positivity_certificate([1,-1])

    def test_exact_factorization(self):
        coeff=[1,-1,-1,1,1,-1,0];positivity_certificate(coeff)
        for d in range(1,31):
            for n in range(d+1):
                x=F(n,d);p=polynomial_value(coeff,x)
                self.assertEqual(4*p,(1-x)*((2*x*x-1)**2+3))
                self.assertEqual(p>0,n<d)
        # Samples test arithmetic only; universal claim rests on coefficient identity and square positivity.

    def test_snapshot_prefixes_and_components(self):
        r=json.loads((ROOT/'validation/discounted_diversion/report.json').read_text())
        self.assertEqual(evaluate(),r)
        for condition in r['conditions']:
            for gate in condition['exit_conditions']:
                for prefix in gate['prefixes']:
                    for row in prefix['evaluations']:
                        f=lambda v:F(v['numerator'],v['denominator'])
                        self.assertEqual(f(row['request_increment']),f(row['request_cash'])-f(row['no_request_cash']))
                        self.assertEqual(f(row['request_increment']),sum(map(f,row['component_increments'].values()),F(0)))
        observed=[p['evaluations'][-1]['request_increment']['numerator'] for p in r['conditions'][1]['exit_conditions'][1]['prefixes']]
        self.assertEqual(observed,[1,0,-1,0,1,0,0])

if __name__=='__main__':unittest.main()
