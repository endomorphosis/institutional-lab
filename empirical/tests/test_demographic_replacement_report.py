import json
from pathlib import Path
import unittest
from empirical.v20.replacement import evaluate


class ReplacementReportTests(unittest.TestCase):
    def test_reproduction_and_resolution(self):
        retained=json.loads((Path(__file__).resolve().parents[2]/'validation/demographic_replacement/report.json').read_text())
        self.assertEqual(evaluate(),retained)
        for name,rows in retained['schedules'].items():
            self.assertEqual([r['steps_per_year'] for r in rows],[12,24,48])
            for r in rows:
                self.assertLess(r['net_reproduction'],1)
                self.assertLess(r['intrinsic_rate_per_year'],0)
                self.assertLess(abs(r['renewal_residual']),1e-12)
            self.assertLess(abs(rows[-1]['net_reproduction']-rows[0]['net_reproduction']),1e-6)
            if name=='empirical_table':self.assertLess(abs(rows[-1]['net_reproduction']-rows[0]['net_reproduction']),1e-13)
