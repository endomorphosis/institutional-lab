import json
from pathlib import Path
import unittest
from institutional_lab.budget_allocation_comparator import StockBudgetWorld,run_pair,evaluate
from institutional_lab.integrated_society import IntegratedConfig
from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.paired_exit_assay import _rng_states
from institutional_lab.multilevel import REGIMES

class AllocationTests(unittest.TestCase):
    def test_lowest_stock_unit_allocation_and_pid_tie(self):
        w=StockBudgetWorld(seed=0,external_budget=4,config=IntegratedConfig(**dict(SETTINGS,horizon=1)),regimes=REGIMES)
        people=sorted(w.living(),key=lambda p:p.pid)
        for p in people:
            target=0 if p==people[0] else 1 if p==people[1] else 8
            w.societies[0]['bank']+=p.food-target;p.food=target
        rng=_rng_states(w);old=w.inventory();w._release()
        self.assertEqual([(g['account'],g['amount']) for g in w.budget_history[0]['grants']],
            [('person:'+str(people[0].pid),3),('person:'+str(people[1].pid),1)])
        self.assertEqual(w.inventory()-old,4);self.assertEqual(w.external_remaining,0)
        self.assertEqual(_rng_states(w),rng)
        w._release();self.assertEqual(w.budget_history[-1]['released'],0)

    def test_zero_budget_same_outcomes(self):
        pair=run_pair(ticks=3,budget=0)
        for field in ('cohort','person_moves','total_meals','final_inventory','observation_sha256','final_rng_sha256'):
            self.assertEqual(pair['arms'][0][field],pair['arms'][1][field])
        self.assertTrue(pair['matched_release_schedule']);self.assertIsNone(pair['first_closing_rng_divergence'])

    def test_release_cap_unused_balance(self):
        pair=run_pair(ticks=1,budget=1000)
        self.assertTrue(pair['matched_release_schedule'])
        for a in pair['arms']:self.assertEqual((a['released'],a['unused_escrow']),(20,980))

    def test_retained_prior_readiness_parity_and_conservation(self):
        root=Path(__file__).resolve().parents[1];result=evaluate()
        self.assertEqual(result,json.loads((root/'validation/budget_allocation_comparator/report.json').read_text()))
        prior=json.loads((root/'validation/budgeted_migration_policy/report.json').read_text())
        for c,p in zip(result['cases'],prior['cases']):
            readiness=c['arms'][0];old=p['arms'][1]
            for field in ('cohort','released','unused_escrow','journal_sha256','person_moves','household_moves','transport_food','total_meals','final_living','growth','outflows','observation_sha256','final_rng_sha256'):
                self.assertEqual(readiness[field],old[field])
            self.assertEqual(readiness['grant_history'],old['budget_history'])
            self.assertTrue(c['matched_release_schedule'])
            for arm in c['arms']:
                self.assertEqual(arm['released']+arm['unused_escrow'],120)
                self.assertEqual([r['released'] for r in arm['grant_history']],[20]*6+[0]*6)
                self.assertEqual(arm['final_inventory']+sum(arm['outflows'].values())+arm['unused_escrow'],c['initial_inventory']+arm['growth']+120)
                for r in arm['grant_history']:
                    self.assertEqual(sum(g['amount'] for g in r['grants']),r['released'])
            self.assertTrue(all(g['account'].startswith('person:') for r in c['arms'][1]['grant_history'] for g in r['grants']))

    def test_invalid(self):
        for kw in ({'budget':True},{'ticks':0},{'seed':True},{'environment':'bad'}):
            with self.assertRaises(ValueError):run_pair(**kw)
