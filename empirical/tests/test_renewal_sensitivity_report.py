import json
from pathlib import Path
import unittest
from empirical.v20.renewal_sensitivity import evaluate


class ReportTests(unittest.TestCase):
    def test_retained(self):
        r=json.loads((Path(__file__).resolve().parents[2]/'validation/renewal_sensitivity/report.json').read_text())
        self.assertEqual(evaluate(),r)
        for s in r['schedules'].values():
            self.assertEqual(len(s['fertility_bins']),8)
            self.assertEqual(len(s['female_mortality_years']),50)
            self.assertLess(abs(s['discounted_kernel_mass']-1),1e-12)
