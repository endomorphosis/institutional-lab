import json
from pathlib import Path
import unittest
from empirical.v21.integer_households import evaluate


class IntegerHouseholdDiagnosticTests(unittest.TestCase):
    def test_retained_reproduction_and_coverage(self):
        r=evaluate()
        self.assertEqual(r,json.loads(Path('validation/integer_households/report.json').read_text()))
        self.assertEqual(set(r['finite_size_diagnostics']),{'30','100','1000','10000'})
        self.assertEqual(r['thousand_household_template']['source_households_weighted'],132737145)
        self.assertEqual(sum(c['households'] for c in r['thousand_household_template']['cells']),1000)
        self.assertEqual(len(r['thousand_household_template']['cells']),640)
        self.assertEqual(len(r['source_sha256']),64)
