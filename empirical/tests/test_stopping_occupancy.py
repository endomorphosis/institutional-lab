import json
from fractions import Fraction as F
from pathlib import Path
import unittest
from empirical.v24.stopping_occupancy import retained


class OccupancyReportTests(unittest.TestCase):
    def test_report_and_aggregate_identities(self):
        r=json.loads((Path(__file__).resolve().parents[2]/'validation/stopping_occupancy/report.json').read_text())
        self.assertEqual(retained(),r);self.assertEqual(r['audit_count'],2772)
        self.assertEqual(len(r['summaries']),18)
        def no_float(value):
            self.assertNotIsInstance(value,float)
            if isinstance(value,dict):
                for x in value.values():no_float(x)
            elif isinstance(value,list):
                for x in value:no_float(x)
        no_float(r['summaries'])
        for s in r['summaries']:
            self.assertEqual(F(s['mean_value']),F(s['mean_discounted_receipts'])+F(s['mean_discounted_extraction']))
            self.assertEqual(F(s['mean_regret']),sum(F(v) for row in s['regret_contributions_by_time_state'] for v in row))
            self.assertEqual(sum(map(F,s['extraction_mass_by_time']))+F(s['mean_terminal_unextracted_mass']),1)
            self.assertEqual(F(s['opening_mass_by_time'][0]),1)
            self.assertEqual(sum(F(g['mean_regret']) for g in s['by_gain'])/7,F(s['mean_regret']))
            for left,right,stops in zip(s['opening_mass_by_time'],s['opening_mass_by_time'][1:],s['extraction_mass_by_time']):
                self.assertEqual(F(left)-F(stops),F(right))
