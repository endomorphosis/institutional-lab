from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.institutional_first_passage import first_passage,expected_hitting_updates
from institutional_lab.empirical_institutional_revision import DirectPVGame
from institutional_lab.institutional_stationarity import transitions,stationary
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_game import _hash
from empirical.v24.institutional_first_passage import assessment
from empirical.v24.institutional_revision import assessment as revision_assessment
from empirical.v22.evaluate import ROOT


def gaussian_reference(rows,target):
    states=[i for i in range(len(rows)) if i!=target];a=[]
    for i in states:
        probabilities={i:rows[i][1],i-1:rows[i][0],i+1:rows[i][2]}
        a.append([F(i==j)-probabilities.get(j,0) for j in states]+[F(1)])
    for k in range(len(states)):
        pivot=next(i for i in range(k,len(states)) if a[i][k])
        a[k],a[pivot]=a[pivot],a[k]
        divisor=a[k][k];a[k]=[v/divisor for v in a[k]]
        for i in range(len(states)):
            if i!=k:
                factor=a[i][k];a[i]=[x-factor*y for x,y in zip(a[i],a[k])]
    answer=[F(0)]*len(rows)
    for i,state in enumerate(states):answer[state]=a[i][-1]
    return answer


class PassageTests(unittest.TestCase):
    def test_gaussian_all_targets_poisson_and_renewal(self):
        for loss in (-3,0,2,20):
            for mu in (F(1,100),F(1,2),F(99,100)):
                game=DirectPVGame(loss);rows=transitions(game,4,mu);original=deepcopy(rows)
                result=first_passage(rows);times=result['expected_updates']
                for target in range(5):
                    reference=gaussian_reference(rows,target)
                    self.assertEqual(tuple(t[target] for t in times),tuple(reference))
                    for i in range(5):
                        if i!=target:
                            rhs=1+rows[i][1]*times[i][target]
                            if i:rhs+=rows[i][0]*times[i-1][target]
                            if i<4:rhs+=rows[i][2]*times[i+1][target]
                            self.assertEqual(times[i][target],rhs)
                pi=stationary(game,4,mu)
                self.assertEqual(result['renewal_stationary_endpoint_probabilities'],(pi[0],pi[-1]))
                self.assertEqual(result['boundary_holding_updates'],(1/mu,1/mu))
                self.assertEqual(rows,original)
        neutral=first_passage(transitions(DirectPVGame(0,g=0,B=0),4,F(1,100)))['expected_updates']
        for i in range(5):
            for j in range(5):self.assertEqual(neutral[i][j],neutral[4-i][4-j])

    def test_hand_chain_and_guards(self):
        rows=((0,F(1,2),F(1,2)),(F(1,2),0,F(1,2)),(F(1,2),F(1,2),0))
        self.assertEqual(first_passage(rows)['expected_updates'],((0,2,6),(4,0,4),(6,2,0)))
        self.assertEqual(expected_hitting_updates(rows,start=0,target=2),6)
        for start,target in ((True,0),(0,3),(-1,0),(0,1.0)):
            with self.assertRaises(ValueError):expected_hitting_updates(rows,start=start,target=target)
        bad=[None,[],rows[:2],rows*2,((0,1,0),)+rows[1:],((F(1,2),0,F(1,2)),)+rows[1:],((0,True,0),)+rows[1:],((0,.5,.5),)+rows[1:],((0,1-F(1,2**4097),F(1,2**4097)),)+rows[1:]]
        for value in bad:
            with self.assertRaises(ValueError):first_passage(value)

    def test_result_budget_on_valid_input_rows(self):
        epsilon=F(1,2**4095)
        rows=((0,1-epsilon,epsilon),)+((F(1,2),F(1,2)-epsilon,epsilon),)*3+((F(1,2),F(1,2),0),)
        with self.assertRaisesRegex(ValueError,'bit budget'):
            first_passage(rows)

    def test_retained_sources_links_and_cli(self):
        profile=load_capacity_profile();path=ROOT/'sources/monthly.csv'
        result=assessment(path,profile);upstream=revision_assessment(path,profile)
        self.assertEqual(result['revision_assessment_sha256'],_hash(upstream))
        retained=json.loads(Path('validation/institutional_first_passage/stress_assessment.json').read_text())
        for key,value in result.items():self.assertEqual(retained[key],value)
        count=0
        for m,es in result['cases'].items():
            for e,c in es.items():
                for ep,v in c['endpoints'].items():
                    count+=1
                    self.assertEqual(v['revision_assay_sha256'],_hash(upstream['cases'][m][e]['endpoints'][ep]['revision']))
        self.assertEqual(count,12)
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'result.json';cmd=[sys.executable,'-m','empirical.v24.institutional_first_passage','--output',str(output)]
            process=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(process.returncode,0,process.stderr)
            self.assertEqual(json.loads(output.read_text()),retained)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-first-passage.json'
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0)
            self.assertFalse(forbidden.exists())

if __name__=='__main__':unittest.main()
