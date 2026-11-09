import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from empirical.v24.calibration_sensitivity import assessment,fit_window,WINDOWS
from empirical.v24.labor_exit_bridge import fit_exact_core
from empirical.v24.finite_support_bridge import assessment as support_assessment
from empirical.v24.institutional_revision import assessment as revision_assessment
from empirical.v22.evaluate import ROOT,CORE,STATES
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_game import _hash


class SensitivityTests(unittest.TestCase):
    def test_exact_windows_independent_sums_and_prior_parity(self):
        path=ROOT/'sources/monthly.csv'
        with path.open() as stream:rows=list(csv.DictReader(stream))
        for window,start in ((12,'2023-01'),(18,'2022-07'),(24,'2022-01')):
            matrix,fit=fit_window(path,window)
            self.assertEqual(fit['training_months'][0],start);self.assertEqual(fit['training_months'][-1],'2023-12')
            selected=[r for r in rows if start<=r['month']<='2023-12'];self.assertEqual(len(selected),window)
            for i,s in enumerate(STATES):
                totals=[sum((F(r[s+t]) for r in selected),F(0)) for t in STATES]
                self.assertEqual(matrix[i],tuple(v/sum(totals) for v in totals))
        self.assertEqual(fit_window(path,24)[0],fit_exact_core(path)[0])
        profile=load_capacity_profile();new=assessment(path,profile)
        old=support_assessment(path,profile);revision=revision_assessment(path,profile)
        for env,case in new['fits']['pooled_24']['cases'].items():
            self.assertEqual(case['finite_support_assay_sha256'],_hash(old['cases']['fitted_core'][env]['finite_support']))
            for ep,v in case['endpoints'].items():self.assertEqual(v['revision_assay_sha256'],_hash(revision['cases']['fitted_core'][env]['endpoints'][ep]['revision']))
        for env,value in new['sensitivity'].items():
            for ep,summary in value['endpoint_mean_honor_sensitivity'].items():
                values={k:F(v['cases'][env]['endpoints'][ep]['mean_honor_strategy_fraction']) for k,v in new['fits'].items()}
                self.assertEqual(summary['minimizing_fit_ids'],[k for k,v in values.items() if v==min(values.values())])
                self.assertEqual(summary['maximizing_fit_ids'],[k for k,v in values.items() if v==max(values.values())])
        self.assertEqual(len(new['sensitivity']['departure_blocked']['endpoint_mean_honor_sensitivity']['lower']['minimizing_fit_ids']),3)

    def test_no_postorigin_influence_hand_fixture_and_guards(self):
        path=ROOT/'sources/monthly.csv';profile=load_capacity_profile()
        with path.open() as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        with tempfile.TemporaryDirectory() as directory:
            altered=Path(directory)/'changed.csv'
            def save():
                with altered.open('w',newline='') as stream:
                    writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            for row in rows:
                if row['month'].startswith('2024'):row['EE']=str(F(row['EE'])+1000)
            save();self.assertEqual(assessment(path,profile),assessment(altered,profile))
            for row in rows:
                if '2022-01'<=row['month']<='2023-12':
                    for key in CORE:row[key]='2' if key[0]==key[1] else '1'
            save()
            expected=tuple(tuple(F(1,2) if i==j else F(1,4) for j in range(3)) for i in range(3))
            for window in WINDOWS:self.assertEqual(fit_window(altered,window)[0],expected)
            rows[1]['EE']='1e-1000000000';save()
            with self.assertRaisesRegex(ValueError,'bounded plain decimals'):fit_window(altered,24)
        for window in (True,12.0,0,6,25):
            with self.assertRaises(ValueError):fit_window(path,window)

    def test_reproduction_cli_and_historical_artifacts(self):
        historical=[Path('validation/empirical_exit_finite_support/stress_assessment.json'),Path('validation/empirical_institutional_revision/stress_assessment.json')]
        before=[hashlib.sha256(p.read_bytes()).hexdigest() for p in historical]
        result=assessment(ROOT/'sources/monthly.csv',load_capacity_profile())
        retained=json.loads(Path('validation/calibration_institutional_sensitivity/stress_assessment.json').read_text())
        for k,v in result.items():self.assertEqual(retained[k],v)
        self.assertEqual(sum(len(c['endpoints']) for f in result['fits'].values() for c in f['cases'].values()),18)
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'result.json';cmd=[sys.executable,'-m','empirical.v24.calibration_sensitivity','--output',str(output)]
            process=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(process.returncode,0,process.stderr)
            self.assertEqual(json.loads(output.read_text()),retained)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-sensitivity.json'
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(before,[hashlib.sha256(p.read_bytes()).hexdigest() for p in historical])

if __name__=='__main__':unittest.main()
