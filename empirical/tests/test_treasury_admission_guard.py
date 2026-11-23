from itertools import product
import json
from pathlib import Path
import unittest

from institutional_lab.multilevel import REGIMES
from validation.treasury_admission_guard.assay import DESIGN, guard, run, summary


class TreasuryAdmissionGuardTests(unittest.TestCase):
    def test_whole_household_and_inclusive_headroom(self):
        grants = [dict(household=[1,2],payer=0,pid=1,amount=2),
                  dict(household=[1,2],payer=0,pid=2,amount=2),
                  dict(household=[3],payer=0,pid=3,amount=1)]
        food = {1:2, 2:1, 3:0}
        self.assertEqual(guard(grants,food,{0:0},3), (grants[2:],grants[:2]))
        self.assertEqual(guard(grants,food,{0:1},3), (grants,[]))
        self.assertEqual(guard(grants,food,{0:-5},3), (grants[2:],grants[:2]))

    def test_independent_food_level_enumeration(self):
        # For each opening margin, compare the protected bank and resident
        # buffers by counting unmet unit levels rather than grant leakage.
        for pre1,pre2,n1,n2,opening in product(range(4),range(4),range(1,4),range(1,4),range(-2,4)):
            pre = [pre1,pre2]
            grants = [dict(household=[i],payer=0,pid=i,amount=n)
                      for i,n in enumerate((n1,n2))]
            kept,_ = guard(grants,dict(enumerate(pre)),{0:opening},3)
            def shortfall(foods):
                return sum(food<unit for food in foods for unit in (1,2,3))
            expected = []
            food = pre[:]
            paid = 0
            for g in grants:
                proposed = food[:]
                proposed[g['pid']] += g['amount']
                funds = opening+6+shortfall(pre)-paid-g['amount']
                if funds-(6+shortfall(proposed)) >= min(0,opening):
                    food = proposed
                    paid += g['amount']
                    expected.append(g)
            self.assertEqual(kept, expected)

    def test_pinned_case_and_panel_coverage(self):
        path = Path(__file__).resolve().parents[2] / 'validation/treasury_admission_guard/report.json'
        report = json.loads(path.read_text())
        self.assertEqual(report['design'], DESIGN)
        self.assertEqual(report['phases'],192)
        self.assertEqual(len({(r['env'],r['seed'],tuple(r['regimes'])) for r in report['cases']}),24)
        self.assertEqual(report['pooled']['guarded_closures'],0)
        self.assertEqual(report['cases'][0]['metrics'],summary(run('abundant',739,REGIMES)))


if __name__ == '__main__':
    unittest.main()
