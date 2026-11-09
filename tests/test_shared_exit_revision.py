from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.shared_exit_revision import revision_model,simulate_revision,PROFILES
from institutional_lab.shared_exit_game import evaluate_shared_exit
from empirical.v24.shared_exit_revision import assessment
from empirical.v22.evaluate import ROOT


def people():
    return [dict(id='a',owner=0,owner_pv=3,priority=0,affordable=True,demand_H=False,demand_D=True),dict(id='b',owner=1,owner_pv=5,priority=1,affordable=True,demand_H=False,demand_D=True)]

class RevisionTests(unittest.TestCase):
    def test_independent_payoff_transition_and_stationary(self):
        for capacity in (0,1,2):
            game=evaluate_shared_exit(people(),capacity=capacity,extraction_gains=(4,4))
            for epsilon in (F(1,10),F(1,2),F(1)):
                result=revision_model(people(),capacity=capacity,extraction_gains=(4,4),epsilon=epsilon)
                matrix=tuple(tuple(map(F,row)) for row in result['transition_matrix']);pi=tuple(map(F,result['stationary']))
                for i,state in enumerate(PROFILES):
                    expected=[F(0)]*4
                    for owner in (0,1):
                        choices=[a+state[1] if owner==0 else state[0]+a for a in 'HD']
                        utilities=[F(game['outcomes'][p]['owner_payoffs'][owner]) for p in choices]
                        winners=[p for p,u in zip(choices,utilities) if u==max(utilities)]
                        for destination in choices:expected[PROFILES.index(destination)]+=epsilon/4
                        for destination in winners:expected[PROFILES.index(destination)]+=(1-epsilon)/(2*len(winners))
                    self.assertEqual(tuple(expected),matrix[i]);self.assertEqual(sum(matrix[i]),1)
                self.assertEqual(sum(pi),1);self.assertTrue(all(p>0 for p in pi))
                for j in range(4):self.assertEqual(sum(pi[i]*matrix[i][j] for i in range(4)),pi[j])
                if epsilon==1:self.assertEqual(pi,(F(1,4),)*4)
        ties=revision_model(people(),capacity=0,extraction_gains=(0,0))
        self.assertEqual(tuple(map(F,ties['stationary'])),(F(1,4),)*4)
        base=revision_model(people(),capacity=1,extraction_gains=(4,4))
        scaled=people()
        for r in scaled:r['owner_pv']*=7
        self.assertEqual(base['transition_matrix'],revision_model(scaled,capacity=1,extraction_gains=(28,28))['transition_matrix'])

    def test_seed_rng_immutability_and_bounds(self):
        model=revision_model(people(),capacity=1,extraction_gains=(4,4));before=deepcopy(model);rng=random.getstate()
        a=simulate_revision(model,initial_profile='HH',updates=1000,seed=3)
        self.assertEqual(a,simulate_revision(model,initial_profile='HH',updates=1000,seed=3))
        self.assertEqual(sum(a['occupancy_counts']),1001);self.assertEqual(model,before);self.assertEqual(random.getstate(),rng)
        zero=simulate_revision(model,initial_profile='DH',updates=0,seed=0);self.assertEqual(zero['occupancy_counts'],[0,0,1,0])
        for epsilon in (True,0,1.0,F(1,2**33),2):
            with self.assertRaises(ValueError):revision_model(people(),capacity=1,extraction_gains=(4,4),epsilon=epsilon)
        for options in (dict(updates=True),dict(updates=100001),dict(seed=True),dict(seed=-1),dict(seed=2**64),dict(initial_profile='X')):
            args=dict(initial_profile='HH',updates=10,seed=0);args.update(options)
            with self.assertRaises(ValueError):simulate_revision(model,**args)
        for token in ('1e-999999999','1/0','-1','1/'+str(2**65)):
            bad=deepcopy(model);bad['transition_matrix'][0][0]=token
            with self.assertRaises(ValueError):simulate_revision(bad,initial_profile='HH',updates=1,seed=0)

    def test_retained_runner_and_prior_preservation(self):
        old=Path('validation/shared_exit_game/stress_assessment.json');before=old.read_bytes()
        report=assessment(ROOT/'sources/monthly.csv')
        self.assertEqual(report['cases']['one_shared_slot']['model']['stationary'],['209/8000','191/8000','551/8000','7049/8000'])
        self.assertEqual(report['cases']['ample_shared_slots']['model']['stationary'],['19/400','1/400','361/400','19/400'])
        retained=json.loads(Path('validation/shared_exit_revision/stress_assessment.json').read_text())
        for k,v in report.items():self.assertEqual(retained[k],v)
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.shared_exit_revision','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-revision2.json'
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(before,old.read_bytes())

if __name__=='__main__':unittest.main()
