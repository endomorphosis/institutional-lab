import csv
import json
from pathlib import Path
import tempfile
import unittest
from empirical.v24.exit_decision_diagnostic import evaluate,retained,ROOT


class DecisionReportTests(unittest.TestCase):
    def test_snapshot(self):
        report=json.loads((Path(__file__).resolve().parents[2]/'validation/exit_decision/report.json').read_text())
        self.assertEqual(retained(),report)
        self.assertEqual(len(report['endpoints']),24)

    def test_final_target_cannot_change_frozen_choices(self):
        path=ROOT/'sources/monthly.csv';before=evaluate(path)
        with path.open(newline='') as f:
            reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
        rows[-1]['EE']=str(float(rows[-1]['EE'])+1)
        with tempfile.TemporaryDirectory() as d:
            altered=Path(d)/'monthly.csv'
            with altered.open('w',newline='') as f:
                writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            after=evaluate(altered)
        for a,b in zip(before['endpoints'],after['endpoints']):
            self.assertEqual(a['frozen_prediction_sha256'],b['frozen_prediction_sha256'])
            for name in a['models']:
                for state in 'EUN':
                    self.assertEqual([x['forecast_action'] for x in a['models'][name][state]['points']],
                                     [x['forecast_action'] for x in b['models'][name][state]['points']])
        self.assertNotEqual(before['endpoints'][-1]['models'],after['endpoints'][-1]['models'])
