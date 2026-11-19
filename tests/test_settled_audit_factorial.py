import json
from pathlib import Path
from copy import deepcopy
import unittest
from institutional_lab.settled_audit_factorial import evaluate,receipt_timeline
from institutional_lab.settled_diversion_exit import evaluate as protocol
ROOT=Path(__file__).resolve().parents[1]

class SettledAuditTests(unittest.TestCase):
    def test_invalid_switch_and_unclassified_cash(self):
        with self.assertRaises(ValueError):protocol(audit_effective=0)
        arm=dict(source_cash_events=[dict(tick=1,destination='person:5',cause='unknown',amount=1)],total={'original_executive_source_cash':1})
        with self.assertRaises(ArithmeticError):receipt_timeline(arm,5)

    def test_reproduction_and_controls(self):
        r=json.loads((ROOT/'validation/settled_audit_factorial/report.json').read_text())
        self.assertEqual(evaluate(),r)
        prior=json.loads((ROOT/'validation/settled_diversion_exit/report.json').read_text())
        self.assertEqual(r['conditions'][1]['protocol'],prior)
        off,on=[c['protocol'] for c in r['conditions']]
        self.assertEqual(off['arms'][:2],on['arms'][:2])
        for i in range(4):
            self.assertEqual(off['arms'][i]['onset_settlement'],on['arms'][i]['onset_settlement'])
            self.assertEqual(off['arms'][i]['migration_result'],on['arms'][i]['migration_result'])
            self.assertEqual(off['arms'][i]['audit_events'],[])
            if i>=2:self.assertTrue(on['arms'][i]['audit_events'])
        for c in r['conditions']:
            for timeline,arm in zip(c['fixed_executive_receipt_timelines'],c['protocol']['arms']):
                self.assertEqual(sum(t['total'] for t in timeline),arm['total']['original_executive_source_cash'])
                for t in timeline:self.assertEqual(t['total'],sum(t['components'].values()))
        for f,v in r['audit_on_minus_off_exit_request_interaction'].items():self.assertEqual(v,on['interaction'][f]-off['interaction'][f])

if __name__=='__main__':unittest.main()
