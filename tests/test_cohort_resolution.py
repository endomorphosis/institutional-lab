import csv
import copy
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.cohort_resolution import normalize_runs
from institutional_lab.cohort_ensemble import summarize_vectors
from institutional_lab.empirical_exit_game import _hash
from empirical.v24.cohort_resolution import assessment
from empirical.v22.evaluate import ROOT

class ResolutionTests(unittest.TestCase):
    def test_exact_scaling_and_identities(self):
        rows=[(F(3,2),2,3,1,2,F(7,2)),(4,F(1,3),5,3,2,F(13,3)),(1,5,1,0,1,6)]
        raw=summarize_vectors(rows)
        for n in (20,40,100):
            result=normalize_runs(rows,n=n);scale=(F(2,n),F(2,n),F(1,n),F(2,n),F(2,n),F(1,n));s=result['summary']
            for row in result['runs']:
                v=tuple(map(F,row));self.assertEqual(v[5],(v[0]+v[1])/2);self.assertEqual(v[2],(v[3]+v[4])/2)
            for i in range(6):
                self.assertEqual(F(s['mean'][i]),scale[i]*raw['mean'][i]);self.assertAlmostEqual(s['mcse'][i],float(scale[i])*raw['mcse'][i])
                for j in range(6):self.assertEqual(F(s['unbiased_sample_covariance'][i][j]),scale[i]*scale[j]*raw['unbiased_sample_covariance'][i][j])
            self.assertEqual(normalize_runs(rows[::-1],n=n)['summary'],s)
        for n in (True,0,30,101):
            with self.assertRaises(ValueError):normalize_runs(rows,n=n)
        for row in ((1,2,0,0,0,4),(1,2,3,1,1,3),(1,2,F(1,2),F(1,2),0,3),(1,2,11,11,0,3),(-1,2,0,0,0,1)):
            with self.assertRaises(ValueError):normalize_runs([row,row],n=20)
        zero=normalize_runs([(0,0,0,0,0,0)]*2,n=20);self.assertEqual(zero['summary']['mcse'],[0.0]*6)

    def test_baseline_and_future_invariance(self):
        path=ROOT/'sources/monthly.csv';result=assessment(path)
        self.assertEqual(result['cases']['20']['construction']['integer_state_counts'],[12,0,8]);self.assertIn('U',result['cases']['20']['absent_states'])
        self.assertLess(F(result['cases']['20']['signed_share_errors'][1]),0)
        previous=json.loads(Path('validation/source_margin_cohort/stress_assessment.json').read_text())
        self.assertEqual(result['cases']['100']['construction'],previous['construction'])
        for owner,rules in previous['cases'].items():
            for rule,raw in rules.items():self.assertEqual(result['cases']['100']['results'][owner][rule]['raw_ensemble_sha256'],_hash(raw))
        with path.open() as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        changed=copy.deepcopy(rows)
        for row in changed:
            if row['month'].startswith('2024'):
                for key in fields[1:]:row[key]=str(F(row[key])+9)
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/'data.csv'
            with target.open('w',newline='') as stream:writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(changed)
            self.assertEqual(assessment(target),result)

    def test_retained_cli(self):
        saved=json.loads(Path('validation/cohort_resolution/stress_assessment.json').read_text());actual=assessment(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(saved[key],actual[key])
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.cohort_resolution','--output',str(output)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0);self.assertEqual(json.loads(output.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
