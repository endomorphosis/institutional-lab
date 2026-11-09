from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import unittest
import subprocess
import sys
import tempfile
from copy import deepcopy
from institutional_lab.institutional_transient import transient_assessment,numerical_transient
from institutional_lab.empirical_institutional_revision import DirectPVGame
from institutional_lab.institutional_stationarity import transitions,stationary
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from empirical.v24.institutional_transient import assessment
from empirical.v22.evaluate import ROOT

class TransientTests(unittest.TestCase):
    def test_independent_path_enumeration(self):
        rows=((0,F(1,2),F(1,2)),(F(1,3),F(1,3),F(1,3)),(F(1,4),F(3,4),0))
        original=deepcopy(rows)
        for start,target,horizon in product(range(3),range(3),range(5)):
            result=transient_assessment(rows,start=start,target=target,horizon=horizon)
            final=[F(0)]*3;hit=F(0)
            for path in product(range(3),repeat=horizon):
                probability=F(1);previous=start
                for state in path:
                    probability*=rows[previous][state-previous+1] if abs(state-previous)<=1 else 0
                    previous=state
                final[previous]+=probability
                if target in (start,)+path:hit+=probability
            self.assertEqual(result['final_distribution'],tuple(final));self.assertEqual(result['ever_hit_by_horizon'],hit)
            self.assertEqual(sum(final),1)
            self.assertLessEqual(result['target_occupancy_at_horizon'],hit)
            self.assertEqual(sorted(result['first_hit_cdf']),list(result['first_hit_cdf']))
        self.assertEqual(rows,original)

    def test_numerical_oracle_and_long_horizon(self):
        for start,target,loss in product((0,2,4),(0,4),(-3,0,20)):
            rows=transitions(DirectPVGame(loss),4,F(1,100))
            numeric=numerical_transient(rows,start=start,target=target,horizons=(0,1,2,3,4,25,100,500))
            for h in range(5):
                exact=transient_assessment(rows,start=start,target=target,horizon=h)
                record=numeric['records'][h]
                for a,b in zip(record['final_distribution'],exact['final_distribution']):self.assertAlmostEqual(a,float(b),places=14)
                self.assertAlmostEqual(record['ever_hit_by_horizon'],float(exact['ever_hit_by_horizon']),places=14)
            pi=stationary(DirectPVGame(loss),4,F(1,100))
            distances=[sum(abs(p-float(q)) for p,q in zip(record['final_distribution'],pi))/2 for record in numeric['records'].values()]
            for a,b in zip(distances,distances[1:]):self.assertLessEqual(b,a+1e-13)
            cdf=[r['ever_hit_by_horizon'] for r in numeric['records'].values()]
            self.assertEqual(cdf,sorted(cdf))
            for record in numeric['records'].values():self.assertLessEqual(record['target_occupancy_at_horizon'],record['ever_hit_by_horizon']+1e-13)
            self.assertLess(numeric['diagnostics']['max_probability_mass_residual'],1e-12)
            self.assertGreaterEqual(numeric['diagnostics']['minimum_probability'],0)
            self.assertLessEqual(numeric['diagnostics']['maximum_probability'],1+1e-12)

    def test_guards(self):
        rows=transitions(DirectPVGame(0),4,F(1,100))
        for horizon in (True,-1,5,1.0):
            with self.assertRaises(ValueError):transient_assessment(rows,start=0,target=4,horizon=horizon)
        for horizons in ((),(True,),(-1,),(1001,),(2,1),(1,1)):
            with self.assertRaises(ValueError):numerical_transient(rows,start=0,target=4,horizons=horizons)
        for function,options in ((transient_assessment,dict(horizon=4)),(numerical_transient,dict(horizons=(4,)))):
            for start,target in ((True,0),(0,5),(-1,0)):
                with self.assertRaises(ValueError):function(rows,start=start,target=target,**options)
            with self.assertRaises(ValueError):function(((0,1,0),)*3,start=0,target=2,**options)

    def test_exact_result_budget(self):
        eps=F(1,2**3500)
        rows=((0,1-eps,eps),(eps,1-2*eps,eps),(eps,1-eps,0))
        with self.assertRaisesRegex(ValueError,'bit budget'):
            transient_assessment(rows,start=0,target=2,horizon=4)

    def test_underflow_and_cli(self):
        eps=F(1,2**1100)
        rows=((0,1-eps,eps),(F(1,2),0,F(1,2)),(F(1,2),F(1,2),0))
        with self.assertRaisesRegex(ValueError,'underflows'):
            numerical_transient(rows,start=0,target=2,horizons=(25,))
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'result.json'
            command=[sys.executable,'-m','empirical.v24.institutional_transient','--output',str(output)]
            process=subprocess.run(command,capture_output=True,text=True)
            self.assertEqual(process.returncode,0,process.stderr)
            self.assertEqual(json.loads(output.read_text()),json.loads(Path('validation/institutional_transient/stress_assessment.json').read_text()))
            self.assertNotEqual(subprocess.run(command,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-transient.json'
            self.assertNotEqual(subprocess.run(command[:-1]+[str(forbidden)],capture_output=True).returncode,0)
            self.assertFalse(forbidden.exists())

    def test_retained_and_source_links(self):
        result=assessment(ROOT/'sources/monthly.csv',load_capacity_profile())
        retained=json.loads(Path('validation/institutional_transient/stress_assessment.json').read_text())
        for key,value in json.loads(json.dumps(result)).items():self.assertEqual(retained[key],value)
        case=result['cases']['fitted_core']['ample_slots']['endpoints']['upper']
        h=case['starts']['0']['numerical_horizons']['4']['records']
        self.assertAlmostEqual(h[500]['ever_hit_by_horizon'],.8546462078882073,places=12)
        self.assertAlmostEqual(h[500]['target_occupancy_at_horizon'],.7069303972921076,places=12)
        self.assertEqual(sum(len(c['endpoints']) for es in result['cases'].values() for c in es.values()),12)

if __name__=='__main__':unittest.main()
