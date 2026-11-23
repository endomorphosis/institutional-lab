from collections import Counter
from hashlib import sha256
from itertools import permutations
import json
import unittest

from institutional_lab.multilevel import REGIMES
from validation.native_incumbent_horizons.assay import DESIGN as PRIOR
from validation.native_diversion_placement.assay import DESIGN, evaluate, render


class NativeDiversionPlacementTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = evaluate()

    def test_complete_fixed_design_and_retained_bytes(self):
        r = self.result
        self.assertEqual(r['design_sha256'],sha256(DESIGN.read_bytes()).hexdigest())
        self.assertEqual(render(r)+'\n',DESIGN.with_name('report.json').read_text())
        self.assertEqual(len(r['cases']),72)
        groups = Counter((v['environment'],v['seed'],tuple(v['placement']),v['site']) for v in r['cases'])
        self.assertEqual(set(groups.values()),{1})
        self.assertEqual(set(key[2] for key in groups),set(permutations(REGIMES)))
        slots = Counter((v['initial_regime'],v['site']) for v in r['cases'])
        self.assertEqual(set(slots.values()),{8})
        self.assertEqual(len(slots),9)

    def test_all_sums_and_paired_openings(self):
        by_start = {}
        interactions = []
        for c in self.result['cases']:
            key = c['environment'],c['seed'],tuple(c['placement'])
            by_start.setdefault(key,set()).add(c['opening_sha256'])
            for label in ('closed','open'):
                for arm in ('no','request'):
                    budget = c[label][arm]
                    self.assertEqual(budget[4],c['opening_food']+budget[0]+budget[1]+budget[2]-budget[3])
            earlier = c['closed']['request'][4]-c['closed']['no'][4]
            later = c['open']['request'][4]-c['open']['no'][4]
            self.assertEqual(c['open_minus_closed'][4],later-earlier)
            interactions.append(later-earlier)
        self.assertTrue(all(len(x)==1 for x in by_start.values()))
        pooled = self.result['pooled']['open_minus_closed']
        self.assertEqual(pooled['totals'][4],sum(interactions))
        self.assertEqual(pooled['food_signs'],[sum(x<0 for x in interactions),
                                                interactions.count(0),
                                                sum(x>0 for x in interactions)])

    def test_historic_placement_and_site_unchanged(self):
        old = json.loads(PRIOR.with_name('report.json').read_text())
        old = {(c['env'],c['seed']):c for c in old['pairs']}
        witnessed = 0
        for c in self.result['cases']:
            if tuple(c['placement'])!=REGIMES or c['site']!=0:
                continue
            p = old[c['environment'],c['seed']]
            self.assertEqual((c['opening_sha256'],c['actor'],c['opening_food']),
                             (p['opening'],p['actor'],p['opening_food']))
            for label in ('closed','open'):
                for arm in ('no','request','delta'):
                    self.assertEqual(c[label][arm],p[label][arm][1])
            witnessed += 1
        self.assertEqual(witnessed,4)

    def test_stated_sensitivity_keeps_the_complete_panel(self):
        cases = self.result['cases']
        self.assertEqual(self.result['pooled']['first_stage'],[72,72])
        subset = [c for c in cases if not (c['seed']==608 and c['site']==1 and
                  c['placement']==['resident_vote','hereditary','neo_monarchy'])]
        self.assertEqual(len(subset),70)
        self.assertEqual(sum(c['open_minus_closed'][4] for c in subset),-40)
        neo = [c for c in self.result['by_regime_site'] if c['regime']=='neo_monarchy']
        self.assertEqual([c['open_minus_closed']['totals'][4] for c in neo],[16,-2,-2])
