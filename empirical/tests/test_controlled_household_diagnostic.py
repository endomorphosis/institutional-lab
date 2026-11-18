from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from empirical.v21.controlled_households import evaluate


class ControlledHouseholdDiagnosticTests(unittest.TestCase):
    def test_retained_reproduction_and_source_controls(self):
        r=evaluate()
        self.assertEqual(r,json.loads(Path('validation/controlled_households/report.json').read_text()))
        old=json.loads(Path('validation/integer_households/report.json').read_text())
        self.assertEqual(r['source_sha256'],old['source_sha256'])
        self.assertEqual(r['source_bytes'],old['source_bytes'])
        for n,c in r['cases'].items():
            self.assertEqual(c['household_only_diagnostics'],old['finite_size_diagnostics'][n])
            p=c['controlled_size_plan'];self.assertTrue(p['feasible_within_size_quota_box'])
            self.assertEqual(sum(p['size_households']),int(n))
            self.assertEqual(sum(size*x for size,x in enumerate(p['size_households'],1)),c['target_resident_slots'])
            self.assertEqual(c['target_resident_slots'],(F(c['source_implied_slots_exact'])+F(1,2))//1)
        template=r['thousand_household_template']
        self.assertEqual(sum(c['households'] for c in template['cells']),1000)
        self.assertEqual(sum(c['resident_slots'] for c in template['cells']),2456)
