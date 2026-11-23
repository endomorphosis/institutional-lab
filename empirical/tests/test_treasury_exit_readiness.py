from collections import Counter
import json
from pathlib import Path
import unittest

from validation.treasury_exit_readiness.assay import evaluate, run


class TreasuryExitReadinessTests(unittest.TestCase):
    def test_zero_cap_is_identical(self):
        for p in run(0, 'abundant', cap=0, ticks=3):
            self.assertEqual(p['grants'], [])
            self.assertEqual(p['baseline'], p['external']['outcome'])
            self.assertEqual(p['baseline'], p['treasury']['outcome'])

    def test_matched_payees_and_protected_stock(self):
        n = 0
        for p in run(1, 'abundant', ticks=12):
            paid = Counter()
            credited = set()
            for g in p['grants']:
                self.assertIn(g['pid'], g['household'])
                self.assertNotIn(g['pid'], credited)
                credited.add(g['pid'])
                paid[g['payer']] += g['amount']
            for i,v in paid.items():
                self.assertLessEqual(v,8)
                self.assertGreaterEqual(p['treasury']['banks'][i],6)
                self.assertEqual(p['opening_banks'][i]-p['treasury']['banks'][i],v)
            self.assertEqual(p['external']['banks'],p['opening_banks'])
            self.assertEqual(p['external']['private'],p['treasury']['private'])
            n += len(paid)
        self.assertGreater(n,0)

    def test_retained_counterfactual(self):
        path = Path(__file__).resolve().parents[2] / 'validation/treasury_exit_readiness/report.json'
        report = evaluate()
        self.assertEqual(report,json.loads(path.read_text()))
        s = report['summary']
        self.assertEqual(s['phase_count'],48)
        self.assertEqual([s['arm_totals'][a]['person_moves'] for a in ('none','external','treasury')],
                         [83,106,91])


if __name__ == '__main__':
    unittest.main()
