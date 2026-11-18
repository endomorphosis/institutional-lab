from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from empirical.v24.gain_robustness import evaluate


class GainReportTests(unittest.TestCase):
    def test_reproduction_and_reversals(self):
        r=json.loads((Path(__file__).resolve().parents[2]/'validation/gain_robustness/report.json').read_text())
        self.assertEqual(evaluate(),r)
        self.assertEqual(r['endpoint_count'],24)
        for comparisons in r['weightings'].values():
            for c in comparisons:
                self.assertEqual(c['gainwise_order'],'ranking_changes')
                self.assertLess(F(c['infimum']['difference']),0);self.assertGreater(F(c['supremum']['difference']),0)
                self.assertLess(F(c['uniform_gain_mean_difference']),0)
