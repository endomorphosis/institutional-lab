"""Paired accounting checks for native diversion spillovers."""
import json
from collections import Counter
from pathlib import Path
import unittest

from validation.native_diversion_incidence import assay


class IncidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = assay.render(assay.evaluate()) + '\n'
        cls.cases = json.loads(cls.result)['cases']
        cls.old = json.loads(assay.placement.DESIGN.with_name('report.json').read_text())['cases']

    def test_pinned_replay_and_complete_design(self):
        path = Path(assay.__file__).with_name('report.json')
        self.assertEqual(self.result, path.read_text())
        self.assertEqual(len(self.cases), 72)
        self.assertEqual(len({(c['environment'],c['seed'],tuple(c['placement']),c['site'])
                              for c in self.cases}),72)

    def test_actor_reproduces_prior_observer_in_every_arm_pair(self):
        for new, old in zip(self.cases,self.old,strict=True):
            for key in ('environment','seed','placement','site','actor','opening_sha256'):
                self.assertEqual(new[key],old[key])
            for gate in ('closed','open'):
                d = old[gate]['delta']
                self.assertEqual(new[gate]['cohorts']['incumbent']['totals'],[d[4],d[3],d[5]])
            d = old['open_minus_closed']
            self.assertEqual(new['interaction']['incumbent']['totals'],[d[4],d[3],d[5]])

    def test_no_first_settlement_displacement(self):
        for case in self.cases:
            for gate in ('closed','open'):
                row = case[gate]
                self.assertEqual((row['paid'], row['first_spend']), (1,1))
                self.assertEqual(row['first_payments'], {'incumbent:executive_diversion':1})

    def test_partitions_and_signed_person_interactions(self):
        for case in self.cases:
            for cohorts in (case['closed']['cohorts'], case['open']['cohorts'], case['interaction']):
                groups = [cohorts[k] for k in assay.COHORTS[:-1]]
                all_initial = cohorts['all_initial']
                for col in ('totals','food_signs'):
                    self.assertEqual(all_initial[col],list(map(sum,zip(*(g[col] for g in groups)))))
                self.assertEqual(all_initial['n'],sum(g['n'] for g in groups))
                self.assertEqual(all_initial['n'],sum(all_initial['food_signs']))
            for key in assay.COHORTS:
                with self.subTest(key=key):
                    opened = case['open']['cohorts'][key]['totals']
                    closed = case['closed']['cohorts'][key]['totals']
                    self.assertEqual(case['interaction'][key]['totals'],
                                     [a-b for a,b in zip(opened,closed,strict=True)])

    def test_joint_endpoints_and_concentration(self):
        total = lambda k: list(map(sum,zip(*(c['interaction'][k]['totals'] for c in self.cases))))
        self.assertEqual(total('incumbent'),[24,12,1])
        self.assertEqual(total('all_initial'),[-177,12,8])
        by_opening = Counter()
        for c in self.cases:
            by_opening[c['seed'],tuple(c['placement']),c['site']] += c['interaction']['all_initial']['totals'][0]
        self.assertEqual(min(by_opening.values()),-159)

    def test_person_signs_are_not_subtracted_gate_counts(self):
        opened = {1:(2,1,1),2:(-1,0,0),3:(0,0,0)}
        closed = {1:(1,1,1),2:(-1,0,0),3:(1,0,0)}
        diff = {p:assay.difference(opened[p], closed[p]) for p in opened}
        self.assertEqual(assay.measure(diff,[1,2,3]),
                         dict(n=3,totals=[0,0,0],food_signs=[1,1,1]))
