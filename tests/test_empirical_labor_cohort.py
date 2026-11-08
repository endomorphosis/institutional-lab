"""Finite cohort accounting and conditional moment tests, not empirical validity."""
from copy import deepcopy
import math
import random
import unittest
from institutional_lab.empirical_labor import IDENTITY
from institutional_lab.empirical_labor_cohort import simulate_cohort,endpoint_moments


class LaborCohortTests(unittest.TestCase):
    def test_identity_and_synchronous_swap(self):
        out=simulate_cohort((8,3,1),IDENTITY,3,seed=4)
        self.assertEqual(out['final'],(8,3,1))
        swap=((0,1,0),(1,0,0),(0,0,1))
        out=simulate_cohort((8,3,1),swap,2,seed=4)
        self.assertEqual(out['months'][0]['final'],(3,8,1))
        self.assertEqual(out['final'],(8,3,1))
        self.assertEqual(endpoint_moments((8,3,1),swap,2)['covariance'],((0.,0.,0.),)*3)

    def test_analytic_small_moments_and_conservation(self):
        matrix=((.5,.5,0),(0,1,0),(0,0,1))
        moments=endpoint_moments((4,2,3),matrix,2)
        self.assertEqual(moments['mean'],(1,5,3))
        self.assertEqual(moments['covariance'],((.75,-.75,0),(-.75,.75,0),(0,0,0)))
        out=simulate_cohort((4,2,3),matrix,10,seed=12)
        for row in out['months']:
            self.assertEqual(tuple(sum(flow) for flow in row['core_flows']),row['initial'])
            self.assertEqual(tuple(sum(flow[j] for flow in row['core_flows']) for j in range(3)),row['final'])
            self.assertEqual(row['conservation_residual'],0)
            self.assertTrue(all(type(n) is int and n>=0 for flow in row['core_flows'] for n in flow))
        for row in moments['covariance']:self.assertAlmostEqual(sum(row),0)
        for i in range(3):
            for j in range(3):self.assertEqual(moments['covariance'][i][j],moments['covariance'][j][i])

    def test_reproducibility_immutability_and_rng(self):
        counts=[20,10,5];matrix=[[.7,.2,.1],[.3,.5,.2],[.1,.3,.6]]
        before=deepcopy((counts,matrix));global_state=random.getstate()
        first=simulate_cohort(counts,matrix,8,seed=123)
        self.assertEqual(first,simulate_cohort(counts,matrix,8,seed=123))
        self.assertEqual(random.getstate(),global_state)
        self.assertEqual((counts,matrix),before)
        self.assertNotEqual(first['months'],simulate_cohort(counts,matrix,8,seed=124)['months'])

    def test_zero_horizon_empty_cohort_and_roundoff(self):
        self.assertEqual(simulate_cohort((2,3,4),IDENTITY,0,seed=0)['final'],(2,3,4))
        self.assertEqual(simulate_cohort((0,0,0),IDENTITY,1200,seed=0)['final'],(0,0,0))
        matrix=((.2,.3,.5000000000005),(0,1,0),(0,0,1))
        sim=simulate_cohort((10,0,0),matrix,1,seed=1)
        moments=endpoint_moments((10,0,0),matrix,1)
        self.assertEqual(sim['effective_matrix'],moments['effective_matrix'])
        self.assertNotEqual(sim['supplied_matrix'],sim['effective_matrix'])
        self.assertAlmostEqual(sum(moments['mean']),10)
        self.assertEqual(moments['effective_matrix'][1],(0.,1.,0.))

    def test_invalid_and_work_bound(self):
        for counts in ((True,0,0),(-1,0,0),(1.,0,0),(1,2),(10**500,0,0)):
            with self.assertRaises(ValueError):simulate_cohort(counts,IDENTITY,0,seed=0)
        for horizon in (-1,1201,True,1.5,None):
            with self.assertRaises(ValueError):endpoint_moments((1,0,0),IDENTITY,horizon)
        for seed in (-1,True,1.,None,2**64):
            with self.assertRaises(ValueError):simulate_cohort((1,0,0),IDENTITY,1,seed=seed)
        for function in (lambda:simulate_cohort((2000000,0,0),IDENTITY,2,seed=0),
                         lambda:endpoint_moments((2000000,0,0),IDENTITY,2),
                         lambda:simulate_cohort((1,0,0),((1+1e-13,0,0),)*3,1,seed=0),
                         lambda:endpoint_moments((1,0,0),((float('nan'),0,0),)*3,1)):
            with self.assertRaises(ValueError):function()

    def test_seeded_ensemble_matches_conditional_mean(self):
        initial=(30,10,10);matrix=((.7,.2,.1),(.3,.5,.2),(.1,.3,.6));repeats=1000
        moments=endpoint_moments(initial,matrix,3)
        for i in range(3):
            for j in range(3):self.assertEqual(moments['covariance'][i][j],moments['covariance'][j][i])
        finals=[simulate_cohort(initial,matrix,3,seed=i)['final'] for i in range(repeats)]
        for j in range(3):
            mean=sum(row[j] for row in finals)/repeats
            se=math.sqrt(moments['covariance'][j][j]/repeats)
            # Six analytic SEs is a broad conditional smoke bound, not empirical CI.
            self.assertLess(abs(mean-moments['mean'][j]),6*se)

    def test_demo_training_and_output_guards(self):
        import json
        from pathlib import Path
        import subprocess
        import sys
        import tempfile
        from empirical.v22.cohort_demo import demonstration
        from empirical.v22.evaluate import ROOT,load_rows
        rows=load_rows(ROOT/'sources/monthly.csv')
        before=deepcopy(rows);original=demonstration(rows)
        altered=deepcopy(rows)
        for row in altered[25:]:row['EE']+=1000
        self.assertEqual(original,demonstration(altered))
        self.assertEqual(rows,before)
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json'
            cmd=[sys.executable,'-m','empirical.v22.cohort_demo','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            report=json.loads(output.read_text());self.assertIn('source_manifest',report)
            before_bytes=output.read_bytes()
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(before_bytes,output.read_bytes())

    def test_near_absorbing_moments_nonnegative_psd(self):
        matrix=((1,0,0),(.7205172380568814,.2794827619431186,0),
                (.8380449139428491,0,.16195508605715092))
        result=endpoint_moments((0,1,1),matrix,120)
        self.assertLessEqual(result['mean'][0],2)
        self.assertAlmostEqual(sum(result['mean']),2)
        covariance=result['covariance']
        self.assertTrue(all(covariance[i][i]>=0 for i in range(3)))
        for vector in ((1,1,1),(1,-1,0),(0,1,-1),(1,2,-3)):
            quadratic=math.fsum(vector[i]*covariance[i][j]*vector[j] for i in range(3) for j in range(3))
            self.assertGreaterEqual(quadratic,-1e-90)
        self.assertLess(max(map(abs,result['numerical_diagnostics']['covariance_row_sum_residual'])),1e-90)
