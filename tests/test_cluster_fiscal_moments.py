from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.cluster_fiscal_moments import cluster_fiscal_moments
from empirical.v24.cluster_fiscal_moments import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,3),F(1,6)),(F(1,3),F(1,6),F(1,2)),(F(1,6),F(1,2),F(1,3)))

class ClusterFiscalTests(unittest.TestCase):
    def test_independent_two_cluster_grid(self):
        rewards=(6,1,2);delta=F(3,4)
        def payoff(state,ticket):
            u=F(2*ticket+1,12);cumulative=F(0)
            for j,p in enumerate(P[state]):
                cumulative+=p
                if u<cumulative:return rewards[j]*delta
        for states in product(range(3),repeat=4):
            tables=[[[int(states[2*g+owner]==s) for s in range(3)] for owner in range(2)] for g in range(2)]
            result=cluster_fiscal_moments(tables,P,rewards,delta);law={}
            for a,b in product(range(6),repeat=2):
                cash=(payoff(states[0],a)+payoff(states[2],b),payoff(states[1],a)+payoff(states[3],b))
                law[cash]=law.get(cash,F(0))+F(1,36)
            mean=[sum(p*x[i] for x,p in law.items()) for i in range(2)]
            cov=[[sum(p*(x[i]-mean[i])*(x[j]-mean[j]) for x,p in law.items()) for j in range(2)] for i in range(2)]
            self.assertEqual(list(map(F,result['expected_receipts'])),mean)
            self.assertEqual([list(map(F,row)) for row in result['receipt_covariance']],cov)
            self.assertEqual(F(result['aggregate_receipt_variance']),sum(sum(row) for row in cov))
            reverse=cluster_fiscal_moments(tables[::-1],P,rewards,delta)
            self.assertEqual(reverse['receipt_covariance'],result['receipt_covariance'])

    def test_boundary_determinism_and_guards(self):
        for tables,rewards,discount in (([],(6,1,2),F(1,2)),([((50,0,0),(0,0,50))],(2,2,2),F(1,2)),([((50,0,0),(0,0,50))],(6,1,2),0)):
            r=cluster_fiscal_moments(tables,P,rewards,discount)
            self.assertTrue(all(F(v)==0 for row in r['receipt_covariance'] for v in row))
        separate=cluster_fiscal_moments([((2,1,1),(0,0,0)),((0,0,0),(2,1,1))],P,(6,1,2),F(1,2))
        self.assertEqual(F(separate['receipt_covariance'][0][1]),0)
        for tables in ([((0,0,0),(0,0,0))],[((101,0,0),(0,0,0))],[((True,0,0),(0,0,0))],[((1,0),(0,0,0))]):
            with self.assertRaises(ValueError):cluster_fiscal_moments(tables,P,(6,1,2),F(1,2))
        for rewards,discount in (((True,1,2),F(1,2)),((-1,1,2),F(1,2)),((6,1,2),1),((6,1,2),.5)):
            with self.assertRaises(ValueError):cluster_fiscal_moments([],P,rewards,discount)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/cluster_fiscal_moments/assessment.json').read_text());actual=assessment(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(actual[key],saved[key])
        cases=list(saved['cases'].values())
        for c in cases:
            self.assertEqual(c['expected_receipts'],cases[0]['expected_receipts'])
            self.assertEqual(c['independent_receipt_covariance'],cases[0]['independent_receipt_covariance'])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.cluster_fiscal_moments','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
