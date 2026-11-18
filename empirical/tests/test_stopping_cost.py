import json
from fractions import Fraction as F
from pathlib import Path
import unittest
from empirical.v24.stopping_cost import retained
from empirical.v24.stopping_exit import retained as old_retained


class CostReportTests(unittest.TestCase):
    def test_retained_and_zero_cost_parity(self):
        root=Path(__file__).resolve().parents[2]
        r=json.loads((root/'validation/stopping_cost/report.json').read_text())
        self.assertEqual(retained(),r)
        self.assertEqual(r['policy_count'],5544);self.assertEqual(r['audit_count'],11088)
        old=json.loads((root/'validation/stopping_occupancy/report.json').read_text())
        for row in r['summaries']:
            value=F(row['mean_discounted_gross_receipts'])-F(row['mean_discounted_operating_cost'])+F(row['mean_discounted_extraction'])
            self.assertEqual(value,F(row['mean_value']))
            self.assertEqual(sum(map(F,row['regret_by_time'])),F(row['mean_regret']))
            self.assertEqual(sum(map(F,row['extraction_mass_by_time']))+F(row['mean_terminal_unextracted_mass']),1)
            if row['cost']==0:
                original=next(s for s in old['summaries'] if all(s[k]==row[k] for k in ('weighting','method','radius')))
                for field in ('mean_value','mean_regret','mean_terminal_unextracted_mass','extraction_mass_by_time'):
                    self.assertEqual(row[field],original[field])
                self.assertEqual(F(row['mean_discounted_operating_cost']),0)
        def no_float(x):
            self.assertNotIsInstance(x,float)
            if isinstance(x,dict):
                for v in x.values():no_float(v)
            elif isinstance(x,list):
                for v in x:no_float(v)
        no_float(r['summaries'])

    def test_existing_stopping_report_unchanged(self):
        root=Path(__file__).resolve().parents[2]
        self.assertEqual(old_retained(),json.loads((root/'validation/stopping_exit/report.json').read_text()))
