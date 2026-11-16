from fractions import Fraction as F
import unittest
from empirical.residential_mobility.numerical_audit import exact_minimizer, decimal_string, audit
from empirical.residential_mobility.shrinkage import load_calibration
from empirical.residential_mobility.geographic import load_state_prior

class NumericalAuditTests(unittest.TestCase):
    def test_exact_clipping_and_tie(self):
        for a,b,x in ((3,1,F(1,3)),(2,-1,F(0)),(2,3,F(1)),(0,0,F(0))):
            self.assertEqual(exact_minimizer(a,b),x)
    def test_invalid(self):
        for a,b in ((-1,0),(0,1),(True,0),(1,False),(1.,1),(1,float('nan'))):
            with self.assertRaises(ValueError): exact_minimizer(a,b)
    def test_regret_identity_at_boundaries(self):
        for a,b in ((3,1),(2,-1),(2,3),(0,0)):
            opt=exact_minimizer(a,b)
            for x in (F(0),F(1,3),F(1)):
                gap=(x-opt)*(a*(x+opt)-2*b)
                self.assertEqual(gap,(a*x*x-2*b*x)-(a*opt*opt-2*b*opt))
                self.assertGreaterEqual(gap,0)
    def test_decimal(self):
        self.assertEqual(decimal_string(F(1,8)),'0.125')
    def test_retained_report(self):
        import json
        from pathlib import Path
        expected=json.loads(Path('validation/residential_mobility_numerical_audit/report.json').read_text())
        self.assertEqual(audit(load_calibration()[0],load_state_prior()[0]),expected)
