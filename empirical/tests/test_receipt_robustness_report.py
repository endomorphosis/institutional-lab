from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from empirical.v24.receipt_robustness import retained


class ReceiptReportTests(unittest.TestCase):
    def test_retained_and_common_receipt_tie(self):
        r=json.loads((Path(__file__).resolve().parents[2]/'validation/receipt_robustness/report.json').read_text())
        self.assertEqual(retained(),r)
        for w,data in r['weightings'].items():
            self.assertEqual(data['comparisons'][0]['uniform_dominance'],'ranking_changes')
            for c in data['comparisons']:
                q=[[F(v) for v in row] for row in c['difference_matrix']]
                self.assertTrue(all(sum(row)==0 for row in q))
                self.assertLessEqual(F(c['minimum']['value']),0)
                self.assertGreaterEqual(F(c['maximum']['value']),0)
            for c in data['comparisons'][1:]:self.assertEqual(c['uniform_dominance'],'first_no_worse')
