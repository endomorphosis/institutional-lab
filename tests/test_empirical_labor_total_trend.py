from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from institutional_lab.empirical_labor_total_trend import fit_total_trend,apply_total_trend
from empirical.v22.total_trend_evaluate import evaluate
from empirical.v22.evaluate import ROOT,load_rows


class TotalTrendTests(unittest.TestCase):
    def test_hand_fit_closure_and_guards(self):
        dates=['2022-'+str(i).zfill(2) for i in range(1,13)]+['2023-01']
        rows=[dict(month=date,E=60+i,U=20,N=20) for i,date in enumerate(dates)];before=deepcopy(rows)
        fit=fit_total_trend(rows);self.assertEqual(fit['monthly_increment'],1)
        result=apply_total_trend((56,28,28),initial_total=112,monthly_increment=1,horizon=12)
        self.assertEqual(result['stocks'],(62,31,31));self.assertEqual(result['forecast_total'],124)
        self.assertEqual(rows,before)
        for history in (rows[:-1],rows[::-1],rows[:5]+rows[6:]+[rows[-1]],None):
            with self.assertRaises(ValueError):fit_total_trend(history)
        for key,value in (('E',True),('U',float('nan')),('N',-1)):
            altered=deepcopy(rows);altered[0][key]=value
            with self.assertRaises(ValueError):fit_total_trend(altered)
        for options in (dict(horizon=True),dict(horizon=13),dict(monthly_increment=-100),dict(initial_total=0),dict(monthly_increment=float('inf'))):
            arguments=dict(initial_total=112,monthly_increment=1,horizon=12);arguments.update(options)
            with self.assertRaises(ValueError):apply_total_trend((56,28,28),**arguments)
        with self.assertRaises(ValueError):apply_total_trend((0,0,0),initial_total=112,monthly_increment=1,horizon=1)
        with self.assertRaises(ValueError):apply_total_trend((1,1,1),initial_total=1e308,monthly_increment=1e308,horizon=12)

    def test_counts_accounting_unchanged_composition_and_reference(self):
        rows=load_rows(ROOT/'sources/monthly.csv');before=deepcopy(rows);report=evaluate(rows)
        expected={1:120.3645833333,3:293.9659090909,6:577.8421052632,12:1269.7692307692}
        for h,count in ((1,24),(3,22),(6,19),(12,13)):
            section=report['by_horizon'][str(h)];self.assertEqual(section['origin_count'],count)
            self.assertEqual(report['common_origin_subset'][str(h)]['origin_count'],13)
            self.assertAlmostEqual(section['metrics']['persistence_trend']['total']['mae'],expected[h],places=6)
            for endpoint in section['endpoints']:
                for name in ('adaptive','expanding_pooled','lagged','persistence'):
                    closed=endpoint['diagnostics'][name+'_closed'];trend=endpoint['diagnostics'][name+'_trend']
                    for a,b in zip(closed['composition_signed_error'],trend['composition_signed_error']):self.assertAlmostEqual(a,b,places=7)
                    for raw,composition,total in zip(trend['raw_signed_error'],trend['composition_signed_error'],trend['total_component_signed_error']):
                        self.assertAlmostEqual(raw,composition+total,places=7)
                    self.assertLess(trend['max_absolute_reconciliation_residual'],1e-7)
        self.assertEqual(rows,before)

    def test_future_rows_cannot_change_any_earlier_forecast(self):
        rows=load_rows(ROOT/'sources/monthly.csv');original=evaluate(rows)
        for cutoff in ('2022-12','2023-06','2024-06'):
            changed=deepcopy(rows)
            for row in changed:
                if row['month']>cutoff:
                    for key in row:
                        if key!='month':row[key]*=1.01
            result=evaluate(changed)
            for month,fit in original['total_trend_fits'].items():
                if month<=cutoff:self.assertEqual(fit,result['total_trend_fits'][month])
            for h,section in original['by_horizon'].items():
                for a,b in zip(section['endpoints'],result['by_horizon'][h]['endpoints']):
                    if a['origin_month']<=cutoff:self.assertEqual(a['predicted_stocks_thousands'],b['predicted_stocks_thousands'])

    def test_reproduction_cli(self):
        report=evaluate(load_rows(ROOT/'sources/monthly.csv'));retained=json.loads(Path('validation/empirical_labor_total_trend/development.json').read_text())
        for k,v in json.loads(json.dumps(report)).items():self.assertEqual(retained[k],v)
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v22.total_trend_evaluate','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained)
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-trend.json'
            self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())

if __name__=='__main__':unittest.main()
