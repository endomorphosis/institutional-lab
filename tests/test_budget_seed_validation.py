import hashlib
import json
from pathlib import Path
import unittest
from institutional_lab.budget_seed_validation import SEEDS, DOMAIN, METRICS, LABELS, COMPARISONS, evaluate, summarize

ROOT = Path(__file__).resolve().parents[1]

class SeedValidationTests(unittest.TestCase):
    def test_frozen_design(self):
        design=json.loads((ROOT/'validation/budget_seed_validation/design.json').read_text())
        self.assertEqual(list(SEEDS),design['seeds'])
        self.assertEqual(len(set(SEEDS)),8)
        self.assertFalse(set(SEEDS)&{0,1})
        self.assertEqual(list(SEEDS),[int.from_bytes(hashlib.sha256((DOMAIN+':'+str(i)).encode()).digest()[:4],'big') for i in range(8)])

    def test_exact_signs_and_means(self):
        cases=[dict(deltas={LABELS[i]+'_minus_'+LABELS[j]: {m:v for m in METRICS} for i,j in COMPARISONS}) for v in (-3,0,2)]
        for fields in summarize(cases).values():
            for row in fields.values():
                self.assertEqual(row,dict(negative=1,zero=1,positive=1,total=-1,minimum=-3,maximum=2,mean=dict(numerator=-1,denominator=3)))
        with self.assertRaises(ValueError): summarize([])

    def test_report_reproduction_and_accounting(self):
        report=json.loads((ROOT/'validation/budget_seed_validation/report.json').read_text())
        self.assertEqual(evaluate(),report)
        self.assertEqual(len(report['cases']),16)
        for c in report['cases']:
            self.assertEqual(set(c['arms']),set(LABELS))
            for name,a in c['arms'].items():
                budget=0 if name=='no_grant' else 120
                self.assertEqual(a['released']+a['unused_escrow'],budget)
                self.assertEqual(sum(a['release_schedule']),a['released'])
                self.assertEqual(len(a['release_schedule']),12)
                self.assertTrue(all(0<=x<=20 for x in a['release_schedule']))
            for i,j in COMPARISONS:
                for m in METRICS:
                    self.assertEqual(c['deltas'][LABELS[i]+'_minus_'+LABELS[j]][m],c['arms'][LABELS[i]][m]-c['arms'][LABELS[j]][m])
        for summary in report['summaries'].values():
            for fields in summary.values():
                for row in fields.values():self.assertEqual(row['negative']+row['zero']+row['positive'],8)

if __name__=='__main__':unittest.main()
