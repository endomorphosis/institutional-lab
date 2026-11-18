from copy import deepcopy
from itertools import permutations
import json
from pathlib import Path
import unittest
from institutional_lab.exit_barrier_factorial import contrasts,FIELDS,evaluate
from institutional_lab.paired_exit_assay import run_pair
from institutional_lab.multilevel import REGIMES


class FactorialTests(unittest.TestCase):
    def test_four_cell_arithmetic(self):
        cells={k:{f:v for f in FIELDS} for k,v in [('00',3),('01',5),('10',7),('11',13)]}
        c=contrasts(cells)
        for v in c.values():self.assertEqual(v,dict(exit_effect_no_barrier=4,exit_effect_requested_barrier=8,barrier_effect_exit_disabled=2,barrier_effect_exit_enabled=6,interaction=4))
        for invalid in ({},dict(cells,extra=cells['00']),{k:dict(v,extra=0) for k,v in cells.items()}):
            with self.assertRaises(ValueError):contrasts(invalid)

    def test_default_identity_and_input_preservation(self):
        baseline=run_pair(seed=0,ticks=3)
        actions=[{'restrict_exit':False} for _ in range(3)];saved=deepcopy(actions)
        explicit=run_pair(seed=0,ticks=3,site_actions=actions)
        self.assertEqual(actions,saved)
        del explicit['site_actions']
        for arm in explicit['arms']:
            self.assertEqual(arm['barrier_accounting'],dict(committed_site_ticks=0,food_charged_within_governance=0,reserved_labor_shifts=0))
            del arm['barrier_accounting']
        self.assertEqual(baseline,explicit)

    def test_request_is_not_free_or_automatic(self):
        pair=run_pair(seed=0,ticks=3,site_actions=[{'restrict_exit':True}]*3)
        for arm in pair['arms']:
            b=arm['barrier_accounting']
            self.assertEqual(b['committed_site_ticks'],b['food_charged_within_governance'])
            self.assertEqual(b['committed_site_ticks'],b['reserved_labor_shifts'])
            self.assertLessEqual(b['committed_site_ticks'],9)
        with self.assertRaises(ValueError):run_pair(ticks=1,site_actions=[{}])
        with self.assertRaises(ValueError):run_pair(ticks=1,site_actions=[{'restrict_exit':True}]*3,config_overrides={'owner_exit_restriction_enabled':False})

    def test_snapshot_and_balance(self):
        r=json.loads((Path(__file__).resolve().parents[1]/'validation/exit_barrier_factorial/report.json').read_text())
        self.assertEqual(evaluate(),r)
        self.assertEqual(len(r['cases']),24)
        for env in ('abundant','constrained'):
            for seed in (0,1):
                chosen=[c for c in r['cases'] if c['environment']==env and c['seed']==seed]
                self.assertEqual({tuple(c['initial_regimes']) for c in chosen},set(permutations(REGIMES)))
        for c in r['cases']:
            for key,cell in c['cells'].items():
                if key[0]=='0':self.assertEqual(cell['committed_person_moves'],0)
                if key[1]=='0':self.assertEqual(cell['barrier_committed_site_ticks'],0)
                self.assertEqual(cell['barrier_food'],cell['barrier_labor'])
                self.assertEqual(cell['barrier_food'],cell['barrier_committed_site_ticks'])
            self.assertEqual(c['contrasts'],contrasts(c['cells']))
