import copy
from fractions import Fraction as F
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from institutional_lab.cohort_labor_exit import simulate_cohort,_draw
from institutional_lab.labor_exit_fiscal_moments import fiscal_moment_distribution
from empirical.v24.cohort_labor_exit import assessment
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,2),F(0)),(F(1,3),F(2,3),F(0)),(F(0),F(0),F(1)))
I=((1,0,0),(0,1,0),(0,0,1))
R=[dict(id='a',owner=0,labor_state='U',priority=0,affordable=True,demand_H=False,demand_D=True),dict(id='b',owner=1,labor_state='E',priority=1,affordable=True,demand_H=False,demand_D=True)]
def run(residents=R,**kw):
    args=dict(labor_matrix=P,net_rewards=(2,1,0),discount=F(1,2),initial_horizon=2,destination_capacity=1,gains_per_resident=(1,1),seed=7,ticks=3)
    args.update(kw);return simulate_cohort(residents,**args)

class CohortTests(unittest.TestCase):
    def test_independent_replay(self):
        for seed in range(20):
            result=run(seed=seed);rng=random.Random(seed);remaining=copy.deepcopy(R);profile='HH';occupied=0;totals=[F(0),F(0)]
            values=list(map(F,result['state_owner_pv']))
            def draw(outcomes):
                from math import lcm
                den=lcm(*(q.denominator for _,q in outcomes));ticket=rng.randrange(den)
                for value,q in outcomes:
                    ticket-=q.numerator*(den//q.denominator)
                    if ticket<0:return value
            for t,row in enumerate(result['history']):
                pay={};selected={}
                for p in ('HH','HD','DH','DD'):
                    selected[p]=[r for r in remaining if r['affordable'] and r['demand_'+p[r['owner']]]][:1-occupied]
                    pay[p]=[sum((values['EUN'.index(r['labor_state'])] for r in remaining if r['owner']==i and r not in selected[p]),F(0))+(sum(r['owner']==i for r in remaining) if p[i]=='D' else 0) for i in (0,1)]
                probabilities={p:F(0) for p in ('HH','HD','DH','DD')}
                for owner in (0,1):
                    alternatives=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD'];utilities=[pay[p][owner] for p in alternatives];best=max(utilities)
                    for p,u in zip(alternatives,utilities):probabilities[p]+=F(1,2)*(F(1,20)+(F(9,10)/utilities.count(best) if u==best else 0))
                profile=draw([(p,q) for p,q in probabilities.items() if q]);moving=selected[profile]
                gain=[F(1,2)**t*sum(r['owner']==i for r in remaining) if profile[i]=='D' else F(0) for i in (0,1)]
                remaining=[r for r in remaining if r not in moving];occupied+=len(moving)
                for r in remaining:r['labor_state']=draw(list(zip('EUN',P['EUN'.index(r['labor_state'])])))
                receipt=[F(1,2)**(t+1)*sum((2,1,0)['EUN'.index(r['labor_state'])] for r in remaining if r['owner']==i) for i in (0,1)]
                self.assertEqual(row['new_departure_ids'],[r['id'] for r in moving]);self.assertEqual(row['post_residents'],remaining)
                self.assertEqual(list(map(F,row['discounted_extraction'])),gain);self.assertEqual(list(map(F,row['discounted_survivor_receipts'])),receipt)
                totals=[totals[i]+gain[i]+receipt[i] for i in (0,1)]
            self.assertEqual(list(map(F,result['discounted_total'])),totals)

    def test_determinism_timing_and_bounds(self):
        original=copy.deepcopy(R);global_state=random.getstate();a=run();self.assertEqual(a,run(list(reversed(R))));self.assertEqual(R,original);self.assertEqual(random.getstate(),global_state)
        self.assertEqual(a['history'][:2],run(ticks=2)['history'])
        willing=[dict(r,demand_H=True) for r in R]
        out=run(willing,labor_matrix=I,destination_capacity=2,initial_profile='DD',ticks=1)
        self.assertEqual(len(out['departed_residents']),2);self.assertEqual(out['discounted_survivor_receipts'],['0','0'])
        self.assertEqual(run([],ticks=12)['discounted_total'],['0','0'])
        self.assertEqual(run(ticks=0)['history'],[])
        z=run(discount=0);self.assertEqual(z['discounted_survivor_receipts'],['0','0'])
        for kwargs in (dict(seed=True),dict(seed=-1),dict(ticks=13),dict(destination_capacity=True),dict(epsilon=0),dict(epsilon=.1),dict(gains_per_resident=(True,0)),dict(initial_profile='xx'),dict(labor_matrix=((1,0,0),)*2)):
            with self.assertRaises(ValueError):run(**kwargs)
        for residents in ([R[0],R[0]],[dict(R[0],labor_state='X')],[dict(R[0],owner=True)],[dict(R[0],demand_D=False,demand_H=True)],R*51):
            with self.assertRaises(ValueError):run(residents)
        with patch('institutional_lab.cohort_labor_exit.WORK_BUDGET',1):
            with self.assertRaises(ValueError):run()
        with patch('institutional_lab.cohort_labor_exit.RESULT_BITS',1):
            with self.assertRaises(ValueError):run()
        with self.assertRaises(ValueError):_draw(random.Random(0),[(0,F(1,2**129)),(1,1-F(1,2**129))])

    def test_tiny_oracle_and_scale_boundary(self):
        from institutional_lab.empirical_labor_exit_bridge import labor_owner_values
        values=labor_owner_values(P,(2,1,0),F(1,2),2)['state_owner_pv']
        tiny=[dict({k:v for k,v in r.items() if k!='labor_state'},owner_pv=values['EUN'.index(r['labor_state'])]) for r in R]
        oracle=fiscal_moment_distribution(tiny,initial_labor_states={r['id']:r['labor_state'] for r in R},labor_matrix=P,net_rewards=(2,1,0),discount=F(1,2),initial_horizon=2,destination_capacity=1,gains_per_resident=(1,1),ticks=1)
        support={(tuple(row['labor_states']),row['profile']) for row in oracle['states'] if F(row['probability'])>0}
        for seed in range(50):
            result=run(seed=seed,ticks=1);states={r['id']:r['labor_state'] for r in result['remaining_residents']}
            self.assertIn((tuple(states.get(r['id'],'outside') for r in R),result['terminal_profile']),support)
        # With zero gain, identical rewards and blocked exits, all policy paths
        # have the same receipts, so the sampled ledger equals the exact mean.
        deterministic=fiscal_moment_distribution([dict(r,owner_pv=F(3,4)) for r in tiny],initial_labor_states={'a':'U','b':'E'},labor_matrix=I,net_rewards=(1,1,1),discount=F(1,2),initial_horizon=2,destination_capacity=0,gains_per_resident=(0,0),ticks=3)
        sampled=run(labor_matrix=I,net_rewards=(1,1,1),destination_capacity=0,gains_per_resident=(0,0))
        self.assertEqual(list(map(F,sampled['discounted_total'])),[F(7,8),F(7,8)])
        self.assertEqual(deterministic['fiscal_ledger']['expected_discounted_total'],sampled['discounted_total'])
        large=[dict(R[i%2],id=f'r{i}',priority=i,affordable=False) for i in range(100)]
        result=run(large,labor_matrix=I,ticks=12,destination_capacity=100)
        self.assertEqual(len(result['remaining_residents']),100)
        saved=copy.deepcopy(result['history'][1]);result['history'][0]['post_residents'][0]['labor_state']='N'
        self.assertEqual(result['history'][1],saved);self.assertEqual(result['remaining_residents'][0]['labor_state'],'U')

    def test_exact_sampler_ticket_counts(self):
        from collections import Counter
        class Ticket:
            def __init__(self,ticket):self.ticket=ticket
            def randrange(self,denominator):
                if denominator!=6:raise AssertionError('wrong common denominator')
                return self.ticket
        outcomes=[('never',F(0)),('one',F(1,6)),('two',F(1,3)),('three',F(1,2))]
        selected=[_draw(Ticket(i),outcomes) for i in range(6)]
        self.assertEqual(selected,['one','two','two','three','three','three'])
        self.assertEqual(Counter(selected),{'one':1,'two':2,'three':3})

    def test_report_and_cli(self):
        path=Path('validation/cohort_labor_exit/stress_assessment.json');saved=json.loads(path.read_text());actual=assessment(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(saved[key],actual[key])
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'report.json';command=[sys.executable,'-m','empirical.v24.cohort_labor_exit','--output',str(output)]
            self.assertEqual(subprocess.run(command,capture_output=True).returncode,0);self.assertEqual(json.loads(output.read_text()),saved)
            self.assertNotEqual(subprocess.run(command,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(command[:-1]+[str(ROOT/'forbidden.json')],capture_output=True).returncode,0)
