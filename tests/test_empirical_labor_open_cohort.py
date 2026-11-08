"""Explicit open-cohort timing, random-total covariance and ledger tests."""
from copy import deepcopy
import math
import random
import unittest
from institutional_lab.empirical_labor import IDENTITY
from institutional_lab.empirical_labor_cohort import endpoint_moments
from institutional_lab.empirical_labor_open_cohort import simulate_open_cohort,open_endpoint_moments


class OpenCohortTests(unittest.TestCase):
    def test_all_exit_and_arrival_timing(self):
        swap=((0,1,0),(1,0,0),(0,0,1))
        out=simulate_open_cohort((5,2,1),swap,exit_probabilities=(1,1,1),arrivals=[(3,4,0),(1,0,2)],horizon_months=2,seed=1)
        self.assertEqual(out['months'][0]['final'],(3,4,0))
        self.assertEqual(out['months'][1]['final'],(1,0,2))
        self.assertEqual(out['cumulative_exits'],15)
        self.assertEqual(out['months'][0]['core_flows'],((0,0,0),)*3)
        noexit=simulate_open_cohort((0,0,0),swap,exit_probabilities=(0,0,0),arrivals=[(3,0,0),(0,0,0)],horizon_months=2,seed=1)
        self.assertEqual(noexit['months'][0]['final'],(3,0,0));self.assertEqual(noexit['final'],(0,3,0))

    def test_hand_random_survival_moments(self):
        out=open_endpoint_moments((2,0,0),IDENTITY,exit_probabilities=(.5,0,0),arrivals=[(1,0,0),(0,0,0)],horizon_months=2)
        self.assertEqual(out['active_mean'],(1,0,0))
        self.assertEqual(out['expected_cumulative_exits'],2)
        self.assertEqual(out['active_covariance'][0][0],.625) # 2*.25*.75 + 1*.5*.5
        for row in out['months']:self.assertAlmostEqual(row['expected_ledger_residual'],0)

    def test_closed_reduction_numerical_stability(self):
        matrix=((.7,.2,.1),(.3,.5,.2),(.1,.3,.6))
        out=open_endpoint_moments((30,10,10),matrix,exit_probabilities=(0,0,0),arrivals=[(0,0,0)]*12,horizon_months=12)
        closed=endpoint_moments((30,10,10),matrix,12)
        self.assertEqual(out['expected_cumulative_exits'],0)
        for a,b in zip(out['active_mean'],closed['mean']):self.assertAlmostEqual(a,b)
        for r,s in zip(out['active_covariance'],closed['covariance']):
            for a,b in zip(r,s):self.assertAlmostEqual(a,b)
        absorbing=open_endpoint_moments((0,1,1),((1,0,0),(.7205172380568814,.2794827619431186,0),(.8380449139428491,0,.16195508605715092)),
            exit_probabilities=(.01,.02,.03),arrivals=[(0,0,0)]*120,horizon_months=120)
        covariance=absorbing['augmented_covariance']
        for i in range(4):
            self.assertGreaterEqual(covariance[i][i],0)
            self.assertAlmostEqual(math.fsum(covariance[i]),0)
            for j in range(4):self.assertEqual(covariance[i][j],covariance[j][i])
        for vector in ((1,1,1,1),(1,-1,0,0),(1,2,-3,4)):
            self.assertGreaterEqual(math.fsum(vector[i]*covariance[i][j]*vector[j] for i in range(4) for j in range(4)),-1e-12)

    def test_reproducibility_ledger_no_mutation(self):
        arrivals=[[1,2,3],[2,0,1]];exit_p=[.2,.3,.1];before=deepcopy((arrivals,exit_p));state=random.getstate()
        kwargs=dict(exit_probabilities=exit_p,arrivals=arrivals,horizon_months=2,seed=42)
        first=simulate_open_cohort((10,20,30),IDENTITY,**kwargs)
        self.assertEqual(first,simulate_open_cohort((10,20,30),IDENTITY,**kwargs))
        self.assertEqual(random.getstate(),state);self.assertEqual((arrivals,exit_p),before)
        for row in first['months']:
            self.assertEqual(row['accounting_residual'],0)
            self.assertEqual(tuple(sum(r)+e for r,e in zip(row['core_flows'],row['exits_by_origin'])),row['initial'])

    def test_invalid_bounds_and_empty(self):
        common=dict(exit_probabilities=(0,0,0),arrivals=[],horizon_months=0)
        self.assertEqual(open_endpoint_moments((0,0,0),IDENTITY,**common)['augmented_mean'],(0,0,0,0))
        for changes in ({'exit_probabilities':(True,0,0)},{'exit_probabilities':(float('nan'),0,0)},
                        {'exit_probabilities':(-.1,0,0)},{'exit_probabilities':(1.1,0,0)},
                        {'arrivals':[(True,0,0)],'horizon_months':1},{'arrivals':[(1,2)],'horizon_months':1},
                        {'arrivals':[(0,0,0)]},{'horizon_months':True},
                        {'arrivals':[(2000001,0,0)],'horizon_months':1}):
            with self.assertRaises(ValueError):open_endpoint_moments((1,0,0),IDENTITY,**(common|changes))
        with self.assertRaises(ValueError):simulate_open_cohort((1,0,0),IDENTITY,**common,seed=True)
        with self.assertRaises(ValueError):open_endpoint_moments((1000000,0,0),IDENTITY,exit_probabilities=(1,1,1),arrivals=[(0,0,0)]*3,horizon_months=3)

    def test_ensemble_conditional_mean_and_random_total_variance(self):
        args=dict(exit_probabilities=(.2,.3,.1),arrivals=[(1,2,0)]*3,horizon_months=3)
        moments=open_endpoint_moments((20,10,10),IDENTITY,**args)
        repeats=1000;finals=[simulate_open_cohort((20,10,10),IDENTITY,**args,seed=i)['final'] for i in range(repeats)]
        for j in range(3):
            observed=math.fsum(row[j] for row in finals)/repeats
            self.assertLess(abs(observed-moments['active_mean'][j]),6*math.sqrt(moments['active_covariance'][j][j]/repeats))
        variance=math.fsum(v for row in moments['active_covariance'] for v in row)
        self.assertGreater(variance,0)
        self.assertAlmostEqual(variance,moments['augmented_covariance'][3][3])

    def test_end_arrivals_shift_mean_not_same_month_covariance(self):
        base=open_endpoint_moments((2,3,4),IDENTITY,exit_probabilities=(.2,.3,.4),arrivals=[(0,0,0)],horizon_months=1)
        added=open_endpoint_moments((2,3,4),IDENTITY,exit_probabilities=(.2,.3,.4),arrivals=[(5,2,1)],horizon_months=1)
        for j,n in enumerate((5,2,1)):self.assertAlmostEqual(added['active_mean'][j]-base['active_mean'][j],n)
        for a,b in zip(added['active_covariance'],base['active_covariance']):
            for x,y in zip(a,b):self.assertAlmostEqual(x,y)
        self.assertEqual(added['arrivals'],((5,2,1),))

    def test_demo_training_and_cli(self):
        import json
        from pathlib import Path
        import subprocess
        import sys
        import tempfile
        from empirical.v22.open_cohort_demo import demonstration
        from empirical.v22.evaluate import ROOT,load_rows
        rows=load_rows(ROOT/'sources/monthly.csv');before=deepcopy(rows);original=demonstration(rows)
        altered=deepcopy(rows)
        for row in altered[25:]:row['EE']+=1000
        self.assertEqual(original,demonstration(altered));self.assertEqual(rows,before)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v22.open_cohort_demo','--output',str(path)]
            result=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(result.returncode,0,result.stderr)
            report=json.loads(path.read_text());self.assertIn('source_manifest',report)
            prior=path.read_bytes();self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(path.read_bytes(),prior)
