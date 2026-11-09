import csv
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from empirical.v24.rolling_share_forecast import evaluate,HORIZONS,METHODS
from empirical.v24.cohort_share_forecast import assessment as fixed_assessment
from empirical.v24.calibration_sensitivity import fit_window
from empirical.v22.evaluate import ROOT,load_rows
from empirical.v22.rolling_origin_evaluate import evaluate as stock_evaluate

class RollingShareTests(unittest.TestCase):
    def test_old_forecast_and_summary_parity(self):
        path=ROOT/'sources/monthly.csv';actual=evaluate(path);old=stock_evaluate(load_rows(path))
        expected_counts={1:24,3:22,6:19,12:13}
        for h in HORIZONS:
            records=actual['by_horizon'][str(h)]['endpoints'];summary=actual['by_horizon'][str(h)]['summary']
            self.assertEqual(len(records),expected_counts[h])
            for exact,reference in zip(records,old['by_horizon'][str(h)]['endpoints']):
                self.assertEqual(exact['origin_month'],reference['origin_month'])
                for method in METHODS:
                    stocks=reference['predicted_stocks_thousands'][method];total=sum(stocks)
                    for a,b in zip(exact['predicted_shares'][method],stocks):self.assertAlmostEqual(float(F(a)),b/total,places=13)
                    error=sum(abs(F(a)-F(b)) for a,b in zip(exact['predicted_shares'][method],exact['observed_shares']))/2
                    self.assertEqual(F(exact['total_variation'][method]),error)
            for method in METHODS:
                self.assertEqual(F(summary['mean_total_variation'][method]),sum(F(r['total_variation'][method]) for r in records)/len(records))
            self.assertEqual(actual['common_origin_subset'][str(h)]['origin_count'],13)
        fixed=fixed_assessment(path)
        for h in HORIZONS:
            record=next(r for r in actual['by_horizon'][str(h)]['endpoints'] if r['origin_month']=='2023-12')
            self.assertEqual(record['predicted_shares']['expanding_pooled'],fixed['evaluation']['endpoints'][str(h)]['source_share_forecast'])
        matrix,_=fit_window(path,24)
        origin=next(r for r in actual['origins'] if r['origin_month']=='2023-12')
        self.assertEqual([[F(v) for v in row] for row in origin['matrices']['expanding_pooled']],[list(row) for row in matrix])

    def test_future_changes_do_not_rewrite_prior_origin(self):
        path=ROOT/'sources/monthly.csv';original=evaluate(path)
        with path.open(newline='') as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        with tempfile.TemporaryDirectory() as tmp:
            changed=Path(tmp)/'future.csv'
            for row in rows:
                if row['month']>'2023-12':
                    row['E']=str(F(row['E'])+1000);row['EE']=str(F(row['EE'])+1000)
            with changed.open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            new=evaluate(changed)
            for a,b in zip(original['origins'],new['origins']):
                if a['origin_month']<='2023-12':self.assertEqual(a,b)
            for h in HORIZONS:
                a=next(r for r in original['by_horizon'][str(h)]['endpoints'] if r['origin_month']=='2023-12')
                b=next(r for r in new['by_horizon'][str(h)]['endpoints'] if r['origin_month']=='2023-12')
                self.assertEqual(a['predicted_shares'],b['predicted_shares'])
                self.assertNotEqual(a['observed_shares'],b['observed_shares'])
            # Missing source calendar rejected; no silent shorter favorable window.
            with changed.open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows[:-1])
            with self.assertRaises(ValueError):evaluate(changed)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/rolling_share_forecast/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(actual[key],saved[key])
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.rolling_share_forecast','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
