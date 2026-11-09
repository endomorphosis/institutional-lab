from copy import deepcopy
from fractions import Fraction as F
from math import lcm
import json
from pathlib import Path
import random
import unittest
import subprocess
import tempfile
import sys
from institutional_lab.coupled_exit_revision import simulate_coupled,current_decision
from institutional_lab.shared_exit_stock import simulate_stock
from empirical.v24.coupled_exit_revision import assessment
from empirical.v22.evaluate import ROOT


def people():
    return [dict(id='a',owner=0,owner_pv=3,priority=0,affordable=True,demand_H=False,demand_D=True),dict(id='b',owner=1,owner_pv=5,priority=1,affordable=True,demand_H=False,demand_D=True)]

class CoupledTests(unittest.TestCase):
    def test_independent_tick_replay_and_prefix(self):
        for capacity in (0,1,2):
            for seed in (0,17,29):
                source=people();before=deepcopy(source);remaining=people();destination=[];profile='HH';rng=random.Random(seed)
                report=simulate_coupled(source,destination_capacity=capacity,gains_per_resident=(4,4),ticks=12,seed=seed)
                for tick,row in enumerate(report['history']):
                    free=capacity-len(destination);counts=[sum(r['owner']==i for r in remaining) for i in (0,1)]
                    utilities={}
                    for p in ('HH','HD','DH','DD'):
                        counter=simulate_stock(remaining,destination_capacity=free,policies=[p])
                        utilities[p]=tuple(F(counter['final_remaining_owner_pv'][i])+(4*counts[i] if p[i]=='D' else 0) for i in (0,1))
                        self.assertEqual(tuple(map(F,row['decision']['payoffs'][p])),utilities[p])
                    owner=rng.randrange(2);profiles=[a+profile[1] if owner==0 else profile[0]+a for a in 'HD']
                    values=[utilities[p][owner] for p in profiles];best=[a for a,v in zip('HD',values) if v==max(values)]
                    probabilities=[F(1,20)+(F(9,10)/len(best) if a in best else 0) for a in 'HD'];denominator=lcm(*(q.denominator for q in probabilities))
                    action='H' if rng.randrange(denominator)<probabilities[0]*denominator else 'D'
                    self.assertEqual(owner,row['selected_owner']);self.assertEqual(action,row['chosen_action']);self.assertEqual(list(map(F,row['action_probabilities_H_D'])),probabilities)
                    profile=action+profile[1] if owner==0 else profile[0]+action
                    step=simulate_stock(remaining,destination_capacity=free,policies=[profile]);moved=step['final_destination_ids']
                    destination+=moved;remaining=[r for r in remaining if r['id'] not in moved]
                    self.assertEqual(row['destination_ids'],destination);self.assertEqual(row['post_origin_ids'],step['final_origin_ids'])
                    self.assertEqual(len(remaining)+len(destination),2);self.assertEqual(len(destination),len(set(destination)))
                    prefix=simulate_coupled(source,destination_capacity=capacity,gains_per_resident=(4,4),ticks=tick+1,seed=seed)
                    self.assertEqual(prefix['history'],report['history'][:tick+1])
                self.assertEqual(source,before)

    def test_empty_ties_no_ghost_rng_and_guards(self):
        empty=current_decision([],free_capacity=2,gains_per_resident=(40,40))
        self.assertEqual(empty['extraction_gain_if_D'],(0,0));self.assertTrue(all(v==(0,0) for v in empty['payoffs'].values()))
        report=simulate_coupled([],destination_capacity=2,gains_per_resident=(40,40),ticks=3)
        self.assertTrue(all(r['action_probabilities_H_D']==['1/2','1/2'] for r in report['history']))
        rng=random.getstate();a=simulate_coupled(people(),destination_capacity=2,gains_per_resident=(4,4),ticks=10,seed=4)
        self.assertEqual(a,simulate_coupled(people(),destination_capacity=2,gains_per_resident=(4,4),ticks=10,seed=4));self.assertEqual(rng,random.getstate())
        self.assertEqual(simulate_coupled(people(),destination_capacity=2,gains_per_resident=(4,4),ticks=0)['final_origin_ids'],[['a'],['b']])
        for options in (dict(ticks=True),dict(ticks=101),dict(seed=-1),dict(seed=True),dict(epsilon=0),dict(epsilon=.1),dict(epsilon=F(1,2**33)),dict(initial_profile='X'),dict(gains_per_resident=(True,4)),dict(gains_per_resident=(-1,4))):
            args=dict(destination_capacity=1,gains_per_resident=(4,4));args.update(options)
            with self.assertRaises(ValueError):simulate_coupled(people(),**args)

    def test_aggregate_budget(self):
        residents=[]
        for i,exponent in enumerate((2011,1999,1997,1993,1987,1979,1973)):
            residents.append(dict(people()[0],id='r'+str(i),priority=i,owner_pv=F(1,2**exponent-1)))
        with self.assertRaisesRegex(ValueError,'bit budget'):
            simulate_coupled(residents,destination_capacity=1,gains_per_resident=(4,4),ticks=0)

    def test_retained_report_and_prior(self):
        prior=Path('validation/shared_exit_stock/stress_assessment.json').read_bytes()
        result=assessment(ROOT/'sources/monthly.csv');retained=json.loads(Path('validation/coupled_exit_revision/stress_assessment.json').read_text())
        for k,v in result.items():self.assertEqual(retained[k],v)
        self.assertEqual(prior,Path('validation/shared_exit_stock/stress_assessment.json').read_bytes())
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.coupled_exit_revision','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-coupled.json'
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())

if __name__=='__main__':unittest.main()
