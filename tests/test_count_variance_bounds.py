from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.count_variance_bounds import count_variance_bounds,_couplings
from empirical.v24.count_variance_bounds import assessment
from empirical.v22.evaluate import ROOT

class CountBoundsTests(unittest.TestCase):
    def test_exhaustive_three_ticket_laws(self):
        # Enumerate every equally weighted three-ticket joint law on three people.
        extrema={}
        for outcomes in product(tuple(product((0,1),repeat=3)),repeat=3):
            p=tuple(F(sum(x[j] for x in outcomes),3) for j in range(3))
            mean=sum(p);variance=sum((F(1,3)*(sum(x)-mean)**2 for x in outcomes),F(0))
            if p not in extrema:extrema[p]=[variance,variance]
            extrema[p]=[min(extrema[p][0],variance),max(extrema[p][1],variance)]
        self.assertEqual(len(extrema),64)
        for p,(low,high) in extrema.items():
            result=count_variance_bounds(p)
            self.assertEqual(F(result['minimum_variance']),low)
            self.assertEqual(F(result['maximum_variance']),high)
            self.assertLessEqual(low,F(result['independent_variance']))
            self.assertLessEqual(F(result['independent_variance']),high)

    def test_witnesses_and_guards(self):
        for p in ([],[0,1],[F(1,7),F(5,11),F(3,13)],[F(1,3)]*100):
            values,low,high=_couplings(p);result=count_variance_bounds(p)
            for witness in (low,high):
                self.assertLessEqual(len(witness),len(p)+1)
                self.assertEqual(sum(w for _,w in witness),1)
                for i,v in enumerate(values):self.assertEqual(sum(w*x[i] for x,w in witness),v)
            counts=[r['count'] for r in result['minimum_count_law']]
            self.assertLessEqual(max(counts)-min(counts),1)
            self.assertEqual(result,count_variance_bounds(tuple(p)))
        for p in ([True],[.5],[-1],[2],[F(1,2**33)],[F(1,2)]*101,'x'):
            with self.assertRaises(ValueError):count_variance_bounds(p)

    def test_report_cli_and_previous_scenarios_inside_bounds(self):
        saved=json.loads(Path('validation/count_variance_bounds/assessment.json').read_text())
        result=assessment(ROOT/'sources/monthly.csv')
        for key in result:self.assertEqual(result[key],saved[key])
        prior=json.loads(Path('validation/quantile_order_sensitivity/assessment.json').read_text())['moments']
        for state,c in saved['coordinates'].items():
            interval=prior['coordinate_variance_ranges'][state]
            self.assertLessEqual(F(c['minimum_variance']),F(interval['minimum']))
            self.assertEqual(F(c['maximum_variance']),F(interval['maximum']))
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'result.json';cmd=[sys.executable,'-m','empirical.v24.count_variance_bounds','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
