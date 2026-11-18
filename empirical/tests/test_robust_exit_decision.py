from fractions import Fraction as F
import csv
import tempfile
import json
from pathlib import Path
import unittest
from empirical.v24.robust_exit_decision import retained,evaluate,ROOT


class RobustSnapshotTests(unittest.TestCase):
    def test_snapshot_and_coverage_implication(self):
        report=json.loads((Path(__file__).resolve().parents[2]/'validation/robust_exit_decision/report.json').read_text())
        self.assertEqual(retained(),report)
        self.assertEqual(len(report['records']),216)
        for row in report['records']:
            scenarios=row['scenarios'];v=F(row['observed_value']);p=F(row['predicted_value'])
            self.assertEqual(F(scenarios[0]['lower']),p)
            self.assertEqual(F(scenarios[0]['upper']),p)
            self.assertEqual(scenarios[0]['changed_actions'],0)
            for prev,now in zip(scenarios,scenarios[1:]):
                self.assertLessEqual(F(now['lower']),F(prev['lower']))
                self.assertGreaterEqual(F(now['upper']),F(prev['upper']))
            for s in scenarios:
                if s['row_covered']:self.assertTrue(s['value_covered'])
                regrets=[max(v,g)-(v if action=='retain' else g) for g,action in enumerate(s['actions'])]
                self.assertEqual(sum(regrets)/7,F(s['grid_mean_regret']))
                if s['value_covered']:
                    for g,regret in enumerate(regrets):
                        worst=min(max(F(0),g-F(s['lower'])),max(F(0),F(s['upper'])-g))
                        self.assertLessEqual(regret,worst)


    def test_target_does_not_choose_bounds_or_actions(self):
        path=ROOT/'sources/monthly.csv';before=evaluate(path)
        with path.open(newline='') as f:
            reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
        rows[-1]['EE']=str(float(rows[-1]['EE'])+1)
        with tempfile.TemporaryDirectory() as d:
            altered=Path(d)/'monthly.csv'
            with altered.open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            after=evaluate(altered)
        changed=False
        for a,b in zip(before['records'],after['records']):
            self.assertEqual(a['forecast_row_sha256'],b['forecast_row_sha256'])
            for x,y in zip(a['scenarios'],b['scenarios']):
                for field in ('radius','lower','upper','lower_witness','upper_witness','actions','ambiguous_gains','changed_actions'):
                    self.assertEqual(x[field],y[field])
            changed|=a['observed_value']!=b['observed_value']
        self.assertTrue(changed)
