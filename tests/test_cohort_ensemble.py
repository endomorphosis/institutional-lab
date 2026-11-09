import copy
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from institutional_lab.cohort_ensemble import run_ensemble,summarize_vectors
from empirical.v24.cohort_ensemble import assessment
from empirical.v22.evaluate import ROOT

R=[dict(id='a',owner=0,labor_state='E',priority=0,affordable=True,demand_H=False,demand_D=True)]
CONFIG=dict(labor_matrix=((1,0,0),(0,1,0),(0,0,1)),net_rewards=(1,1,1),discount=F(1,2),initial_horizon=2,destination_capacity=0,gains_per_resident=(0,0),ticks=2,epsilon=F(1,10),initial_profile='HH')

class EnsembleTests(unittest.TestCase):
    def test_exact_estimators(self):
        rows=[(F(i,3),-i,i*i,2*i,1,1-F(i,3)) for i in (0,1,3)]
        result=summarize_vectors(rows);self.assertEqual(result,summarize_vectors(rows[::-1]))
        for j in range(6):
            mean=sum((F(row[j]) for row in rows),F(0))/3
            self.assertEqual(result['mean'][j],mean)
            for k in range(6):
                # Independent pairwise-difference identity for unbiased covariance.
                expected=sum((F(rows[a][j])-rows[b][j])*(rows[a][k]-rows[b][k]) for a in range(3) for b in range(a))/(3*2)
                self.assertEqual(result['unbiased_sample_covariance'][j][k],expected)
            self.assertAlmostEqual(result['mcse'][j]**2,float(result['unbiased_sample_covariance'][j][j]/3))
        self.assertEqual(summarize_vectors([(1,)*6]*3)['mcse'],[0.0]*6)
        with self.assertRaises(ValueError):summarize_vectors([(True,)*6]*2)
        with patch('institutional_lab.cohort_ensemble.RESULT_BITS',2):
            with self.assertRaises(ValueError):summarize_vectors(rows)
        with self.assertRaises(ValueError):summarize_vectors([(0,)*6, (2**1000,)*6])
        with self.assertRaises(ValueError):summarize_vectors([(0,)*6,(F(1,2**1000),)*6])

    def test_configuration_seed_and_work_guards(self):
        before=copy.deepcopy((R,CONFIG));result=run_ensemble(R,seeds=[5,1,3],configuration=CONFIG)
        self.assertEqual(result,run_ensemble(R,seeds=[3,5,1],configuration=CONFIG));self.assertEqual((R,CONFIG),before)
        self.assertEqual(result['summary']['mcse'],[0.0]*6);self.assertEqual(result['summary']['mean'][0],'3/4')
        for seeds in ([1],[1,1],[True,2],[-1,2],[2**64,1],list(range(33))):
            with self.assertRaises(ValueError):run_ensemble(R,seeds=seeds,configuration=CONFIG)
        for config in ([CONFIG,CONFIG],dict(CONFIG,seed=1),{k:v for k,v in CONFIG.items() if k!='ticks'}):
            with self.assertRaises(ValueError):run_ensemble(R,seeds=[1,2],configuration=config)
        with patch('institutional_lab.cohort_ensemble.WORK_BUDGET',1),patch('institutional_lab.cohort_ensemble.simulate_cohort') as simulator:
            with self.assertRaises(ValueError):run_ensemble(R,seeds=[1,2],configuration=CONFIG)
            simulator.assert_not_called()
        from institutional_lab.cohort_labor_exit import simulate_cohort
        calls=[]
        def changed(*args,**kwargs):
            value=simulate_cohort(*args,**kwargs);calls.append(1)
            if len(calls)>1:value['inputs']['destination_capacity']=1
            return value
        with patch('institutional_lab.cohort_ensemble.simulate_cohort',side_effect=changed):
            with self.assertRaises(ValueError):run_ensemble(R,seeds=[1,2],configuration=CONFIG)

    def test_retained_report_cli_and_tiny_diagnostic(self):
        saved=json.loads(Path('validation/cohort_ensemble/stress_assessment.json').read_text());actual=assessment(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(actual[key],saved[key])
        tiny=actual['tiny_diagnostic'];summary=tiny['ensemble']['summary']
        for i in (0,1):self.assertEqual(F(tiny['sample_minus_exact_fiscal_mean'][i]),F(summary['mean'][i])-F(tiny['exact_fiscal_moments']['mean'][i]))
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'result.json';cmd=[sys.executable,'-m','empirical.v24.cohort_ensemble','--output',str(output)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0);self.assertEqual(json.loads(output.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
