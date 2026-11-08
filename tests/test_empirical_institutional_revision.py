"""Independent exact finite-chain identities and provenance for endpoint stress bridge."""
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.institutional_stationarity import OwnerGame, transitions, stationary, fixation
from institutional_lab.empirical_institutional_revision import DirectPVGame, revision_assessment, _check_results
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_game import _hash
from empirical.v24.institutional_revision import assessment
from empirical.v24.finite_support_bridge import assessment as upstream
from empirical.v22.evaluate import ROOT


class RevisionTests(unittest.TestCase):
    def test_adapter_parity_signed_and_no_discount(self):
        old=OwnerGame()
        new=DirectPVGame(old.exit_loss,g=old.g,L=old.L,B=old.B,S=old.S,fitness_offset=old.fitness_offset)
        self.assertEqual(new.matrix,old.matrix)
        self.assertEqual(transitions(new,4,F(1,100)),transitions(old,4,F(1,100)))
        self.assertEqual(stationary(new,4,F(1,100)),stationary(old,4,F(1,100)))
        self.assertEqual(fixation(new,4),fixation(old,4))
        self.assertEqual(DirectPVGame(F(-2)).matrix[1][0],13)
        self.assertEqual(DirectPVGame(F(2)).matrix[1][0],9)

    def test_chain_identities_all_endpoints(self):
        report=assessment(ROOT/'sources/monthly.csv',load_capacity_profile())
        count=0
        for envs in report['cases'].values():
            for case in envs.values():
                for endpoint in case['endpoints'].values():
                    count+=1;r=endpoint['revision'];n=r['N']
                    rows=[tuple(map(F,row)) for row in r['transition_rows_down_stay_up']]
                    pi=tuple(map(F,r['stationary']));fix=tuple(map(F,r['zero_mutation_fixation_H']))
                    self.assertEqual(sum(pi),1);self.assertTrue(all(p>0 for p in pi))
                    for i,row in enumerate(rows):
                        self.assertEqual(sum(row),1);self.assertTrue(all(p>=0 for p in row))
                        inflow=pi[i]*row[1]
                        if i: inflow+=pi[i-1]*rows[i-1][2]
                        if i<n: inflow+=pi[i+1]*rows[i+1][0]
                        self.assertEqual(inflow,pi[i])
                    for i in range(n):self.assertEqual(pi[i]*rows[i][2],pi[i+1]*rows[i+1][0])
                    self.assertEqual((fix[0],fix[-1]),(0,1))
                    game=DirectPVGame(**{k:F(v) for k,v in r['parameters'].items()})
                    zero=transitions(game,n,0)
                    for i in range(1,n):self.assertEqual(fix[i],sum(zero[i][j]*fix[i+j-1] for j in range(3)))
        self.assertEqual(count,12)

    def test_neutral_and_offset_is_substantive(self):
        game=DirectPVGame(0,g=0,B=0)
        pi=stationary(game,4,F(1,100))
        self.assertEqual(pi,tuple(reversed(pi)))
        self.assertEqual(sum(F(i,4)*p for i,p in enumerate(pi)),F(1,2))
        self.assertEqual(fixation(game,4),tuple(F(i,4) for i in range(5)))
        self.assertNotEqual(stationary(DirectPVGame(2),4,F(1,100)),stationary(DirectPVGame(2,fitness_offset=30),4,F(1,100)))

    def test_guards(self):
        for value in (True,1.0,'1',F(1,2**1025)):
            with self.assertRaises(ValueError):DirectPVGame(value)
        with self.assertRaises(ValueError):DirectPVGame(31)
        for n in (True,1,5,4.0):
            with self.assertRaises(ValueError):revision_assessment(DirectPVGame(1),n=n)
        for mu in (0,1,True,.01,F(1,2**1025)):
            with self.assertRaises(ValueError):revision_assessment(DirectPVGame(1),mutation=mu)
        with self.assertRaises(ValueError):_check_results(F(2**12001))

    def test_provenance_reproduction_and_cli(self):
        profile=load_capacity_profile();path=ROOT/'sources/monthly.csv'
        expected=assessment(path,profile);prior=upstream(path,profile)
        retained=json.loads(Path('validation/empirical_institutional_revision/stress_assessment.json').read_text())
        for key,value in json.loads(json.dumps(expected)).items():self.assertEqual(retained[key],value)
        self.assertEqual(expected['upstream_assessment_sha256'],_hash(prior))
        for method,envs in expected['cases'].items():
            for env,case in envs.items():
                source=prior['cases'][method][env]['finite_support']
                self.assertEqual(case['finite_support_assay_sha256'],_hash(source))
                for ep,details in case['endpoints'].items():
                    self.assertEqual(details['attainable_divisible_mass_witness_sha256'],_hash(source['witnesses'][ep]))
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json'
            command=[sys.executable,'-m','empirical.v24.institutional_revision','--output',str(output)]
            run=subprocess.run(command,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained)
            self.assertNotEqual(subprocess.run(command,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-revision.json'
            self.assertNotEqual(subprocess.run(command[:-1]+[str(forbidden)],capture_output=True).returncode,0)
            self.assertFalse(forbidden.exists())


if __name__=='__main__':unittest.main()
