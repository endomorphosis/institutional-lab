import csv
import json
import tempfile
from fractions import Fraction as F
from pathlib import Path
import unittest
from empirical.v24.stopping_exit import evaluate,retained,ROOT


class StoppingReportTests(unittest.TestCase):
    def test_retained_and_conditional_lower_guarantee(self):
        r=json.loads((Path(__file__).resolve().parents[2]/'validation/stopping_exit/report.json').read_text())
        self.assertEqual(retained(),r);self.assertEqual(len(r['cases']),22)
        for case in r['cases']:
            self.assertEqual(len(case['records']),63)
            for rec in case['records']:
                self.assertTrue(all(F(v)>=0 for v in rec['regrets']))
                for v,o,regret in zip(rec['values'],rec['hindsight_values'],rec['regrets']):
                    self.assertEqual(F(o)-F(v),F(regret))
                if rec['path_rows_covered']:
                    self.assertTrue(all(F(v)>=F(low) for v,low in zip(rec['values'],rec['robust_values'])))

    def test_final_target_cannot_change_policy(self):
        path=ROOT/'sources/monthly.csv';before=evaluate(path)
        with path.open(newline='') as stream:
            reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
        rows[-1]['EE']=str(float(rows[-1]['EE'])+1)
        with tempfile.TemporaryDirectory() as directory:
            altered=Path(directory)/'monthly.csv'
            with altered.open('w',newline='') as stream:
                writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            after=evaluate(altered)
        changed=False
        for a,b in zip(before['cases'],after['cases']):
            self.assertEqual(a['forecast_matrices_sha256'],b['forecast_matrices_sha256'])
            for x,y in zip(a['records'],b['records']):
                for field in ('frozen_policy_sha256','policy_by_remaining','robust_values'):
                    self.assertEqual(x[field],y[field])
                changed|=x['values']!=y['values']
        self.assertTrue(changed)
