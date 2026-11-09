import csv
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from empirical.v24.hindsight_share_diagnostic import evaluate,HORIZONS
from empirical.v24.rolling_share_forecast import evaluate as rolling
from empirical.v22.evaluate import ROOT,load_rows,STATES
from institutional_lab.empirical_labor import fit_transitions,step

class HindsightShareTests(unittest.TestCase):
    def test_independent_float_path_and_exact_identity(self):
        path=ROOT/'sources/monthly.csv';result=evaluate(path);baseline=rolling(path)
        rows=load_rows(path);index={r['month']:i for i,r in enumerate(rows)}
        for h in HORIZONS:
            records=result['by_horizon'][str(h)]['endpoints']
            for actual,frozen in zip(records,baseline['by_horizon'][str(h)]['endpoints']):
                start=index[actual['origin_month']];initial=[rows[start][s] for s in STATES];total=sum(initial);current=[v/total for v in initial]
                for target in rows[start+1:start+h+1]:current=step(current,fit_transitions([target])['matrix'])['final']
                for a,b in zip(actual['hindsight_monthly_shares'],current):self.assertAlmostEqual(float(F(a)),b,places=13)
                self.assertEqual(actual['frozen_pooled_shares'],frozen['predicted_shares']['expanding_pooled'])
                for i in range(3):self.assertEqual(F(actual['frozen_minus_observed'][i]),F(actual['frozen_minus_hindsight'][i])+F(actual['hindsight_minus_observed'][i]))
                self.assertTrue(all(F(v)==0 for v in actual['reconciliation_residual']))
                self.assertEqual(actual['future_core_months'],[r['month'] for r in rows[start+1:start+h+1]])
            for method in ('frozen_pooled','hindsight_monthly','persistence'):
                self.assertEqual(F(result['by_horizon'][str(h)]['summary']['mean_total_variation'][method]),sum(F(r['total_variation'][method]) for r in records)/len(records))
        self.assertIs(result['forecast_valid'],False)

    def test_future_changes_affect_hindsight_not_frozen(self):
        path=ROOT/'sources/monthly.csv';original=evaluate(path)
        with path.open(newline='') as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        with tempfile.TemporaryDirectory() as tmp:
            changed=Path(tmp)/'future.csv'
            for row in rows:
                if row['month']>'2023-12':row['EE']=str(F(row['EE'])+1000)
            with changed.open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            new=evaluate(changed)
            for h in HORIZONS:
                a=next(r for r in original['by_horizon'][str(h)]['endpoints'] if r['origin_month']=='2023-12')
                b=next(r for r in new['by_horizon'][str(h)]['endpoints'] if r['origin_month']=='2023-12')
                self.assertEqual(a['frozen_pooled_shares'],b['frozen_pooled_shares'])
                self.assertEqual(a['observed_shares'],b['observed_shares'])
                self.assertNotEqual(a['hindsight_monthly_shares'],b['hindsight_monthly_shares'])
                self.assertNotEqual(a['future_core_rows_sha256'],b['future_core_rows_sha256'])

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/hindsight_share_diagnostic/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(actual[key],saved[key])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.hindsight_share_diagnostic','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
