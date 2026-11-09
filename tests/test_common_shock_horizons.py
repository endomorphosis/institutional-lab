from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.common_shock_horizons import common_shock_horizons
from institutional_lab.common_shock_moments import survivor_count_moments
from institutional_lab.cohort_composition_risk import composition_moments
from empirical.v24.common_shock_horizons import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,3),F(1,6)),(F(1,3),F(1,6),F(1,2)),(F(1,6),F(1,2),F(1,3)))

class ShockHorizonsTests(unittest.TestCase):
    def test_exhaustive_path_oracle(self):
        def transition(state,ticket):
            cumulative=F(0);u=F(2*ticket+1,12)
            for j,p in enumerate(P[state]):
                cumulative+=p
                if u<cumulative:return j
        for origins in product(range(3),repeat=3):
            counts=tuple(origins.count(j) for j in range(3));actual=common_shock_horizons(counts,P,3)
            law={origins:F(1)}
            for t,row in enumerate(actual['history']):
                mean=[sum(p*x.count(j) for x,p in law.items()) for j in range(3)]
                cov=[[sum(p*(x.count(j)-mean[j])*(x.count(k)-mean[k]) for x,p in law.items()) for k in range(3)] for j in range(3)]
                self.assertEqual(list(map(F,row['expected_counts'])),mean)
                self.assertEqual([list(map(F,x)) for x in row['common_count_covariance']],cov)
                independent=composition_moments(counts,(F(1,3),)*3,P,t)['fixed_counts']
                self.assertEqual(row['independent_count_covariance'],independent['count_covariance'])
                new={}
                for states,p in law.items():
                    for ticket in range(6):
                        dest=tuple(transition(s,ticket) for s in states)
                        new[dest]=new.get(dest,F(0))+p/6
                law=new

    def test_parity_boundary_and_guards(self):
        for counts in ((0,0,0),(1,0,0),(30,20,50)):
            result=common_shock_horizons(counts,P,12)
            previous=survivor_count_moments(counts,P)
            for key in ('expected_counts','common_count_covariance','independent_count_covariance'):
                self.assertEqual(result['history'][1][key],previous[key])
            self.assertEqual(result['history'][:4],common_shock_horizons(counts,P,3)['history'])
            if sum(counts)<=1:
                for row in result['history']:self.assertEqual(row['common_count_covariance'],row['independent_count_covariance'])
        identity=((1,0,0),(0,1,0),(0,0,1))
        for row in common_shock_horizons((20,30,50),identity,12)['history']:
            self.assertEqual(list(map(F,row['expected_counts'])),[20,30,50])
            self.assertTrue(all(F(v)==0 for x in row['common_count_covariance'] for v in x))
        for h in (-1,13,True,1.):
            with self.assertRaises(ValueError):common_shock_horizons((1,0,0),P,h)
        for counts in ((True,0,0),(101,0,0)):
            with self.assertRaises(ValueError):common_shock_horizons(counts,P)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/common_shock_horizons/assessment.json').read_text())
        actual=assessment(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(actual[key],saved[key])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.common_shock_horizons','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
