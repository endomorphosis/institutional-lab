import json
from pathlib import Path
import unittest
from empirical.v20.reproductive_value import evaluate


class ReportTests(unittest.TestCase):
    def test_retained(self):
        r=json.loads((Path(__file__).resolve().parents[2]/'validation/reproductive_value/report.json').read_text())
        self.assertEqual(evaluate(),r)
        for s in r['schedules'].values():
            self.assertEqual(len(s['ages']),101)
            self.assertAlmostEqual(s['total_reproductive_value'],sum(a['population_weighted_value'] for a in s['ages']),places=6)
            self.assertTrue(all(a['uniform_within_age_mean_value']>=0 for a in s['ages']))
