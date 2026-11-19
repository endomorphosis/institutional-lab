import json
from pathlib import Path
import unittest
from institutional_lab.budgeted_migration_policy import BudgetWorld,run_pair,evaluate
from institutional_lab.integrated_society import IntegratedConfig,IntegratedSocietyWorld
from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.paired_exit_assay import _rng_states
from institutional_lab.multilevel import REGIMES

class BudgetTests(unittest.TestCase):
    def test_zero_budget_identity(self):
        cfg=IntegratedConfig(**dict(SETTINGS,horizon=3,exit_enabled=True))
        a=BudgetWorld(seed=0,config=cfg,regimes=REGIMES);b=IntegratedSocietyWorld(seed=0,config=cfg,regimes=REGIMES)
        for _ in range(3):
            a.step();b.step();self.assertEqual(a.report(),b.report());self.assertEqual(a.people,b.people)
            self.assertEqual(_rng_states(a),_rng_states(b));self.assertEqual(a.budget_history[-1]['released'],0)
        pair=run_pair(ticks=2,budget=0)
        self.assertEqual(pair['arms'][0],pair['arms'][1]);self.assertIsNone(pair['first_closing_rng_divergence'])

    def test_finite_budget_unused_and_exhaustion(self):
        rich=run_pair(ticks=1,budget=1000)['arms'][1]
        self.assertEqual(rich['released'],20);self.assertEqual(rich['unused_escrow'],980)
        small=run_pair(ticks=3,budget=1)['arms'][1]
        self.assertEqual([r['released'] for r in small['budget_history']],[1,0,0])
        self.assertEqual(small['unused_escrow'],0)

    def test_preference_signal_grants_are_actual_stock_changes(self):
        cfg=IntegratedConfig(**dict(SETTINGS,horizon=1,exit_enabled=True))
        w=BudgetWorld(seed=0,config=cfg,regimes=REGIMES,external_budget=120)
        opening={p.pid:p.food for p in w.living()};w.step()
        for row in w.observations:
            self.assertEqual(row['stock_change'],w.people[row['pid']].food-opening[row['pid']])
        self.assertEqual(sum(r['released'] for r in w.budget_history),20)

    def test_retained_and_combined_ledger(self):
        root=Path(__file__).resolve().parents[1];result=evaluate()
        self.assertEqual(result,json.loads((root/'validation/budgeted_migration_policy/report.json').read_text()))
        prior=json.loads((root/'validation/migration_admission_audit/report.json').read_text())
        for c,old in zip(result['cases'],prior['cases']):
            self.assertEqual(c['arms'][0]['observation_sha256'],old['observation_sha256'])
            for arm in c['arms']:
                self.assertEqual(arm['released']+arm['unused_escrow'],arm['budget'])
                self.assertEqual(arm['private_released']+arm['public_released'],arm['released'])
                self.assertEqual(arm['final_world_inventory']+sum(arm['outflows'].values())+arm['unused_escrow'],c['initial_world_inventory']+arm['growth']+arm['budget'])
                remaining=arm['budget']
                for row in arm['budget_history']:
                    self.assertEqual(row['escrow_before'],remaining)
                    self.assertEqual(sum(g['amount'] for g in row['grants']),row['released'])
                    self.assertLessEqual(row['released'],min(remaining,20));remaining-=row['released']
                    self.assertEqual(row['escrow_after'],remaining)
                    self.assertEqual(row['inventory_after']-row['inventory_before'],row['released'])

    def test_invalid(self):
        for kw in ({'budget':True},{'budget':-1},{'ticks':0},{'environment':'bad'}):
            with self.assertRaises(ValueError):run_pair(**kw)
        with self.assertRaises(ValueError):BudgetWorld(release_limit=0)
