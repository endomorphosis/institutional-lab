import copy
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from institutional_lab.sampled_initial_cohort import initial_count_moments,sample_initial_counts,sampled_ensemble
from institutional_lab.cohort_labor_exit import simulate_cohort
from institutional_lab.source_margin_cohort import construct_cohorts
from empirical.v24.sampled_initial_cohort import assessment
from empirical.v22.evaluate import ROOT

P=(F(3,5),F(1,10),F(3,10))
C=dict(labor_matrix=((1,0,0),(0,1,0),(0,0,1)),net_rewards=(1,1,1),discount=F(1,2),initial_horizon=2,gains_per_resident=(0,0),ticks=2,destination_capacity=0,epsilon=F(1,10),initial_profile='HH')

class SampledInitialTests(unittest.TestCase):
    def test_multinomial_oracle_and_integer_tickets(self):
        moments=initial_count_moments(P,n=20)
        self.assertEqual(list(map(F,moments['mean'])),[12,2,6])
        for i,p in enumerate(P):
            self.assertEqual(F(moments['probability_state_absent'][i]),(1-p)**20)
            self.assertEqual(sum(map(F,moments['covariance'][i])),0)
            for j,q in enumerate(P):self.assertEqual(F(moments['covariance'][i][j]),20*(p*(1-p) if i==j else -p*q))
        class Tickets:
            def __init__(self):self.i=0
            def randrange(self,n):
                if n!=6:raise AssertionError('denominator')
                answer=self.i%6;self.i+=1;return answer
        with patch('institutional_lab.sampled_initial_cohort.Random',return_value=Tickets()):
            self.assertEqual(sample_initial_counts((F(1,6),F(1,3),F(1,2)),n=20,seed=1),(4,7,9))
        for state in range(3):
            shares=tuple(F(i==state) for i in range(3));counts=sample_initial_counts(shares,n=100,seed=7)
            self.assertEqual(counts,tuple(100 if i==state else 0 for i in range(3)))
            result=initial_count_moments(shares,n=100);self.assertEqual(result['covariance'],[['0']*3]*3)

    def test_seed_separation_reproduction_and_guards(self):
        original=copy.deepcopy(C);global_rng=random.getstate();pairs=[(0,100),(1,101)]
        a=sampled_ensemble(P,n=20,seed_pairs=pairs,ownership='balanced',admission_rule='priority',configuration=C)
        b=sampled_ensemble(P,n=20,seed_pairs=[(0,200),(1,201)],ownership='balanced',admission_rule='priority',configuration=C)
        self.assertEqual([r['initial_counts'] for r in a['runs']],[r['initial_counts'] for r in b['runs']]);self.assertEqual(C,original);self.assertEqual(random.getstate(),global_rng)
        self.assertEqual(a,sampled_ensemble(P,n=20,seed_pairs=[list(pairs[1]),pairs[0]],ownership='balanced',admission_rule='priority',configuration=C))
        self.assertEqual(a,sampled_ensemble(P,n=20,seed_pairs=pairs[::-1],ownership='balanced',admission_rule='priority',configuration=C))
        for row in a['runs']:
            self.assertEqual(sum(row['initial_counts']),20);self.assertEqual([sum(x) for x in row['owner_by_state_counts']],[10,10])
            roster=construct_cohorts(row['initial_counts'],n=20)['cases']['balanced']['residents'];path=simulate_cohort(roster,seed=row['dynamics_seed'],**C)
            self.assertEqual(row['outcomes'][:2],path['discounted_total'])
        self.assertEqual(a['summary']['mcse'],[0.0]*6)
        for pairs_bad in ([(0,1)],[(0,100),(0,101)],[(0,100),(1,100)],[(0,100),(100,101)],[(True,100),(1,101)]):
            with self.assertRaises(ValueError):sampled_ensemble(P,n=20,seed_pairs=pairs_bad,ownership='balanced',admission_rule='priority',configuration=C)
        for shares in ((True,0,0),(F(1,2),)*3,(F(1,2**33),0,1-F(1,2**33))):
            with self.assertRaises(ValueError):sample_initial_counts(shares,n=20,seed=0)
        with self.assertRaises(ValueError):sample_initial_counts(P,n=True,seed=0)
        with patch('institutional_lab.sampled_initial_cohort.MAX_WORK',1),patch('institutional_lab.sampled_initial_cohort.sample_initial_counts') as draw:
            with self.assertRaises(ValueError):sampled_ensemble(P,n=20,seed_pairs=pairs,ownership='balanced',admission_rule='priority',configuration=C)
            draw.assert_not_called()

    def test_report_future_invariance_and_cli(self):
        path=ROOT/'sources/monthly.csv';result=assessment(path);saved=json.loads(Path('validation/sampled_initial_cohort/stress_assessment.json').read_text())
        for key in result:self.assertEqual(result[key],saved[key])
        with path.open() as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        for row in rows:
            if row['month'].startswith('2024'):
                for key in fields[1:]:row[key]=str(F(row[key])+13)
        with tempfile.TemporaryDirectory() as tmp:
            data=Path(tmp)/'data.csv'
            with data.open('w',newline='') as stream:writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            self.assertEqual(assessment(data),result)
            output=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.sampled_initial_cohort','--output',str(output)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0);self.assertEqual(json.loads(output.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
