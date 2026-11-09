import copy
import csv
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.cohort_share_forecast import forecast_shares,evaluate_share_forecasts,HORIZONS
from empirical.v24.cohort_share_forecast import assessment,TARGETS
from empirical.v22.evaluate import ROOT

P=((F(1,2),F(1,2),0),(F(1,3),F(2,3),0),(0,0,1))
S=(F(3,5),F(1,10),F(3,10))

class ShareForecastTests(unittest.TestCase):
    def test_exact_power_and_signed_decomposition(self):
        original=copy.deepcopy((S,P));observed={h:(F(1,2),F(1,4),F(1,4)) for h in HORIZONS}
        result=evaluate_share_forecasts(S,P,observed)
        self.assertEqual((S,P),original);self.assertEqual(forecast_shares(S,P,0),S)
        for h in (1,3):
            oracle=[F(0)]*3
            for path in product(range(3),repeat=h+1):
                probability=S[path[0]]
                for a,b in zip(path,path[1:]):probability*=P[a][b]
                oracle[path[-1]]+=probability
            self.assertEqual(forecast_shares(S,P,h),tuple(oracle))
        triangular=((F(1,2),F(1,2),0),(0,1,0),(0,0,1))
        for h in HORIZONS:self.assertEqual(forecast_shares((1,0,0),triangular,h),(F(1,2)**h,1-F(1,2)**h,0))
        for row in result['endpoints'].values():
            self.assertEqual(sum(map(F,row['source_share_forecast'])),1)
            for rounded in row['rounded_cohorts'].values():
                raw=list(map(F,rounded['error']['signed_share_error']));a=list(map(F,rounded['rounding_signed_component']));b=list(map(F,rounded['dynamics_signed_component']))
                self.assertEqual(raw,[a[i]+b[i] for i in range(3)]);self.assertEqual(rounded['reconciliation_residual'],['0']*3)
                self.assertEqual(F(rounded['error']['total_variation']),sum(map(abs,raw))/2)
                self.assertEqual(F(rounded['error']['mean_absolute_percentage_points']),100*sum(map(abs,raw))/3)
        for args in (((True,0,0),P,1),(S,P,True),(S,P,13),(S,((1.,0,0),)*3,1),(S,((1,1,0),)*3,1)):
            with self.assertRaises(ValueError):forecast_shares(*args)
        with self.assertRaises(ValueError):evaluate_share_forecasts(S,P,{True:S,3:S,6:S,12:S})

    def test_target_change_affects_scores_not_forecasts(self):
        path=ROOT/'sources/monthly.csv';original=assessment(path)
        with path.open() as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        with tempfile.TemporaryDirectory() as tmp:
            target=Path(tmp)/'source.csv'
            def write(data):
                with target.open('w',newline='') as stream:writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(data)
            altered=copy.deepcopy(rows)
            for row in altered:
                if row['month'].startswith('2024'):
                    for key in fields[1:]:row[key]=str(F(row[key])+17)
            write(altered);changed=assessment(target)
            self.assertEqual(original['exact_pre_origin_fit'],changed['exact_pre_origin_fit']);self.assertEqual(original['source_stock_row'],changed['source_stock_row'])
            self.assertEqual(original['target_months'],{str(h):m for h,m in TARGETS.items()})
            for h,a in original['evaluation']['endpoints'].items():
                b=changed['evaluation']['endpoints'][h]
                self.assertEqual(a['source_share_forecast'],b['source_share_forecast']);self.assertEqual(a['persistence_forecast'],b['persistence_forecast']);self.assertNotEqual(a['observed_shares'],b['observed_shares'])
                for n,v in a['rounded_cohorts'].items():
                    self.assertEqual(v['forecast_shares'],b['rounded_cohorts'][n]['forecast_shares']);self.assertEqual(v['rounding_signed_component'],b['rounded_cohorts'][n]['rounding_signed_component'])
                    self.assertNotEqual(v['dynamics_signed_component'],b['rounded_cohorts'][n]['dynamics_signed_component'])
            malformed=copy.deepcopy(rows)
            for row in malformed:
                if row['month']=='2024-03':row['U']='1e-1000000000'
            write(malformed)
            with self.assertRaises(ValueError):assessment(target)
            write(rows[:-1])
            with self.assertRaises(ValueError):assessment(target)

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/cohort_share_forecast/development.json').read_text());actual=assessment(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(actual[key],saved[key])
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.cohort_share_forecast','--output',str(output)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0);self.assertEqual(json.loads(output.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
