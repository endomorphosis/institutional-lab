from hashlib import sha256
import json
import unittest

from validation.native_block_protection.assay import DESIGN as DEVELOPMENT
from validation.native_incumbent_horizons.assay import DESIGN, evaluate, render


class NativeIncumbentHorizonsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = evaluate()

    def test_pinned_design_and_reproducible_report(self):
        design = json.loads(DESIGN.read_text())
        self.assertTrue(set(design['seeds']).isdisjoint(json.loads(DEVELOPMENT.read_text())['seeds']))
        self.assertEqual(self.report['design_sha256'], sha256(DESIGN.read_bytes()).hexdigest())
        self.assertEqual(self.report['horizons'], [1,7,14,21])
        self.assertEqual(DESIGN.with_name('report.json').read_text(), render(self.report)+'\n')
        self.assertEqual({(r['env'],r['seed']) for r in self.report['pairs']},
                         {(e,s) for e in design['environments'] for s in design['seeds']})

    def test_four_way_interaction_and_sign_count_oracle(self):
        rows = self.report['pairs']
        for h in range(4):
            summary = self.report['summaries'][0]['horizons'][h]
            for r in rows:
                expected = []
                for gate in ('open','closed'):
                    base, req = (r[gate][k][h] for k in ('no','request'))
                    for arm in (base,req):
                        self.assertEqual(arm[4]-r['opening_food'],arm[0]+arm[1]+arm[2]-arm[3])
                    expected.append(req[4]-base[4])
                self.assertEqual(r['open_minus_closed'][h][4],expected[0]-expected[1])
            effects = [r['open_minus_closed'][h][4] for r in rows]
            observed = summary['open_minus_closed']
            self.assertEqual(observed['total'][4],sum(effects))
            self.assertEqual(observed['food_signs'],[len([x for x in effects if x<0]),
                                                     effects.count(0),
                                                     len([x for x in effects if x>0])])

    def test_original_aggregate_is_not_robust_to_starts_and_window(self):
        pool = self.report['summaries'][0]
        self.assertEqual(pool['first_stage'], {'open':16,'closed':16})
        early, mid, late = pool['horizons'][1:]
        self.assertEqual((early['open']['total'][0],early['open']['total'][4]), (10,-9))
        self.assertEqual(early['open']['food_signs'], [2,7,7])
        self.assertEqual([v['open_minus_closed']['total'][4] for v in (early,mid,late)], [-17,-7,-1])
        self.assertEqual(late['open']['food_signs'], [1,13,2])
