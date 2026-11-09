import csv
from fractions import Fraction as F
from itertools import combinations,product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.share_trend_forecast import forecast_share_trend,_project_simplex
from empirical.v24.share_trend_forecast import evaluate,HORIZONS
from empirical.v22.evaluate import ROOT

class ShareTrendTests(unittest.TestCase):
    def test_active_set_projection_oracle(self):
        for raw in product((F(-2),F(-1),F(0),F(1),F(2)),repeat=3):
            candidates=[]
            for size in range(1,4):
                for active in combinations(range(3),size):
                    theta=(sum(raw[i] for i in active)-1)/size
                    y=tuple(raw[i]-theta if i in active else F(0) for i in range(3))
                    if min(y)>=0:candidates.append((sum((a-b)**2 for a,b in zip(y,raw)),y))
            expected=min(candidates)[1]
            self.assertEqual(_project_simplex(raw),expected)
        history=[(F(i,12),1-F(i,12),F(0)) for i in range(13)]
        r=forecast_share_trend(history,12)
        self.assertEqual(list(map(F,r['monthly_slope'])),[F(1,12),-F(1,12),0])
        self.assertEqual(list(map(F,r['forecast_shares'])),[1,0,0]);self.assertTrue(r['projection_applied'])
        self.assertFalse(forecast_share_trend(history,0)['projection_applied'])
        flat=[(F(1,3),)*3]*13
        self.assertEqual(forecast_share_trend(flat,12)['forecast_shares'],['1/3']*3)
        for bad,h in ((flat[:-1],1),(flat,13),(flat,True),([[.3,.3,.4]]*13,1)):
            with self.assertRaises(ValueError):forecast_share_trend(bad,h)

    def test_fit_and_future_invariance(self):
        path=ROOT/'sources/monthly.csv';original=evaluate(path)
        with path.open(newline='') as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        for origin,fit in original['fits'].items():
            selected=[r for r in rows if r['month'] in fit['training_months']]
            self.assertEqual(len(selected),13);self.assertEqual(selected[-1]['month'],origin)
            for j,state in enumerate('EUN'):
                y=[F(r[state])/sum(F(r[s]) for s in 'EUN') for r in selected];mean=sum(y)/13
                slope=sum((F(i)-6)*(v-mean) for i,v in enumerate(y))/sum((F(i)-6)**2 for i in range(13))
                self.assertEqual(F(fit['monthly_slope'][j]),slope)
        with tempfile.TemporaryDirectory() as tmp:
            changed=Path(tmp)/'future.csv'
            for r in rows:
                if r['month']>'2023-12':r['E']=str(F(r['E'])+1000)
            with changed.open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            new=evaluate(changed)
            for month,fit in original['fits'].items():
                if month<='2023-12':self.assertEqual(fit,new['fits'][month])
            for h in HORIZONS:
                a=next(r for r in original['by_horizon'][str(h)]['endpoints'] if r['origin_month']=='2023-12')
                b=next(r for r in new['by_horizon'][str(h)]['endpoints'] if r['origin_month']=='2023-12')
                self.assertEqual(a['trend'],b['trend']);self.assertNotEqual(a['observed_shares'],b['observed_shares'])

    def test_report_and_cli(self):
        saved=json.loads(Path('validation/share_trend_forecast/development.json').read_text());actual=evaluate(ROOT/'sources/monthly.csv')
        for key in actual:self.assertEqual(actual[key],saved[key])
        for h,row in saved['by_horizon'].items():
            records=row['endpoints']
            for method in ('share_trend','persistence','expanding_pooled'):
                self.assertEqual(F(row['summary']['mean_total_variation'][method]),sum(F(r['total_variation'][method]) for r in records)/len(records))
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'r.json';cmd=[sys.executable,'-m','empirical.v24.share_trend_forecast','--output',str(path)]
            self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(json.loads(path.read_text()),saved)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(ROOT/'bad.json')],capture_output=True).returncode,0)
