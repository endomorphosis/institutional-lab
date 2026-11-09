import copy
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from institutional_lab.common_labor_shock import common_uniform_intervals
from institutional_lab.common_shock_cohort import simulate_common_shock_cohort,common_shock_ensemble
from institutional_lab.cohort_labor_exit import simulate_cohort
from institutional_lab.labor_coupling import transport
from institutional_lab.cohort_opportunity_audit import audit_opportunities
from empirical.v24.common_shock_cohort import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,3),F(1,6)),(F(1,3),F(1,6),F(1,2)),(F(1,6),F(1,2),F(1,3)))
R=[dict(id=f'r{i}',owner=i%2,labor_state='EUN'[i%3],priority=i,affordable=False,demand_H=False,demand_D=True) for i in range(12)]
C=dict(labor_matrix=P,net_rewards=(2,1,0),discount=F(1,2),initial_horizon=2,destination_capacity=3,gains_per_resident=(0,0),ticks=3,epsilon=1,initial_profile='HH')

class CommonShockTests(unittest.TestCase):
    def test_exhaustive_quantile_tickets_and_tiny_transport(self):
        outcomes=common_uniform_intervals(P);self.assertLessEqual(len(outcomes),7)
        # Independent equally weighted rational grid, avoiding the interval algorithm.
        law={}
        for ticket in range(6):
            u=F(2*ticket+1,12);mapping=[]
            for row in P:
                cumulative=F(0)
                for j,p in enumerate(row):
                    cumulative+=p
                    if u<cumulative:mapping.append(j);break
            key=tuple(mapping);law[key]=law.get(key,F(0))+F(1,6)
        combined={}
        for mapping,p in outcomes:combined[mapping]=combined.get(mapping,F(0))+p
        self.assertEqual(combined,law)
        for a,b in product(range(3),repeat=2):
            joint=tuple(tuple(sum((p for mapping,p in outcomes if mapping[a]==i and mapping[b]==j),F(0)) for j in range(3)) for i in range(3))
            self.assertEqual(joint,transport(P[a],P[b],coupling='common_uniform'))
        for matrix in (((True,0,0),)*3,((F(1,2),)*3,)*3,((1.,0,0),)*3,((F(1,2**33),0,1-F(1,2**33)),)*3):
            with self.assertRaises(ValueError):common_uniform_intervals(matrix)

        with patch('institutional_lab.common_labor_shock.lcm',return_value=2**129):
            with self.assertRaises(ValueError):common_uniform_intervals(P)

    def test_independent_ticket_replay_and_default_parity(self):
        original=copy.deepcopy((R,C));global_rng=random.getstate()
        for seed in range(10):
            actual=simulate_common_shock_cohort(R,seed=seed,**C);rng=random.Random(seed);current=copy.deepcopy(R);profile='HH';cash=[F(0),F(0)]
            for t,row in enumerate(actual['history']):
                # epsilon1: old profile1/2, each one-owner flip1/4; canonical profile order.
                probabilities={p:F(p==profile,2) for p in ('HH','HD','DH','DD')}
                probabilities[('D' if profile[0]=='H' else 'H')+profile[1]]+=F(1,4)
                probabilities[profile[0]+('D' if profile[1]=='H' else 'H')]+=F(1,4)
                ticket=rng.randrange(4)
                for p,q in probabilities.items():
                    ticket-=int(q*4)
                    if ticket<0:profile=p;break
                # Exact source rows use denominator6; one quantile for every survivor.
                u=F(2*rng.randrange(6)+1,12)
                for resident in current:
                    origin='EUN'.index(resident['labor_state']);cumulative=F(0)
                    for j,p in enumerate(P[origin]):
                        cumulative+=p
                        if u<cumulative:resident['labor_state']='EUN'[j];break
                self.assertEqual(row['post_residents'],current);self.assertEqual(row['profile'],profile)
                for owner in (0,1):cash[owner]+=F(1,2)**(t+1)*sum((2,1,0)['EUN'.index(r['labor_state'])] for r in current if r['owner']==owner)
            self.assertEqual(list(map(F,actual['discounted_total'])),cash)
        identity=dict(C,labor_matrix=((1,0,0),(0,1,0),(0,0,1)))
        for roster,config in ((R,identity),(R[:1],C),([],C)):
            a=simulate_cohort(roster,seed=7,**config);b=simulate_common_shock_cohort(roster,seed=7,**config)
            for key in ('history','discounted_total','remaining_residents','departed_residents'):self.assertEqual(a[key],b[key])
        result=simulate_common_shock_cohort(R,seed=7,**C)
        self.assertEqual(result,simulate_common_shock_cohort(R[::-1],seed=7,**C));self.assertEqual(result['history'][:2],simulate_common_shock_cohort(R,seed=7,**dict(C,ticks=2))['history'])
        self.assertFalse(any(x.startswith('Independent policy-invariant') for x in result['limitations']))
        with self.assertRaises(ValueError):audit_opportunities(result)
        with self.assertRaises(ValueError):common_shock_ensemble(R,seeds=[1,1],configuration=C)
        self.assertEqual((R,C),original);self.assertEqual(random.getstate(),global_rng)

    def test_report_old_baseline_and_cli(self):
        saved=json.loads(Path('validation/common_shock_cohort/stress_assessment.json').read_text());actual=assessment(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(saved[key],actual[key])
        previous=json.loads(Path('validation/source_margin_cohort/stress_assessment.json').read_text())
        for name,cases in saved['cases'].items():self.assertEqual(cases['independent'],previous['cases'][name]['priority'])
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.common_shock_cohort','--output',str(output)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0);self.assertEqual(json.loads(output.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
