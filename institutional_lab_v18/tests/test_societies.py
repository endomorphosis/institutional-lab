import unittest
from unittest.mock import patch
from institutional_lab import societies as s
from institutional_lab.governance import Policy
from institutional_lab.kernel import Order


class SocietyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sample = s.run_experiment(seed=0, horizon=60)

    def test_reproducible(self):
        self.assertEqual(self.sample, s.run_experiment(0, 60))

    def test_multiple_generations_and_operational_succession(self):
        final = self.sample['final']
        self.assertEqual(final['world_tick'], 60)
        self.assertGreater(final['births'], 0)
        self.assertGreater(final['maximum_pedigree_depth'], 2)
        self.assertGreater(final['parent_offspring_maturation_events'], 0)
        self.assertTrue(all(i['successions'] > 0 for i in final['institutions'].values()))
        self.assertTrue(all(sum(ledger.values()) == 10 for ledger in final['holdings'].values()))
        self.assertEqual(self.sample['rejected_batches'], 0)

    def test_matched_initial_conditions_not_rule_bonuses(self):
        runs = s.paired_experiments(seeds=[3], horizon=2)['runs']
        self.assertEqual(len({r['initial_physical_population_sha256'] for r in runs}), 1)
        self.assertEqual(len(runs), 4)

    def test_nonresident_shares_keep_issuer_and_franchise(self):
        sim, auth, claims = s.initialize()
        pid = 'S0:founder:0'
        sim.residence[pid] = 'S1'
        origin = {c.identifier: c for c in s._franchise(sim, 'S0', claims)}
        target = {c.identifier: c for c in s._franchise(sim, 'S1', claims)}
        self.assertFalse(origin[pid].resident)
        self.assertEqual(origin[pid].shares, 6)
        self.assertTrue(target[pid].resident)
        self.assertEqual(target[pid].shares, 0)
        sim.population.individuals[pid].alive = False
        sim.population.individuals['S0:founder:4'].age = 4
        s._estate_transfer(sim, claims)
        self.assertEqual(claims['S0']['S0:founder:4'], 6)
        self.assertEqual(sum(claims['S1'].values()), 10)

    def test_children_enroll_on_maturity(self):
        sim, _, claims = s.initialize()
        pid = 'S0:founder:4'
        self.assertNotIn(pid, [c.identifier for c in s._franchise(sim, 'S0', claims)])
        sim.population.individuals[pid].age = 4
        self.assertIn(pid, [c.identifier for c in s._franchise(sim, 'S0', claims)])

    def test_rejected_actions_advance_time_and_keep_extinction(self):
        original = s._plan
        def impossible(*args, **kwargs):
            p = original(*args, **kwargs)
            p['policy'] = Policy(p['policy'].identifier, (Order(args[1], 'mine', 100000),))
            return p
        with patch.object(s, '_plan', impossible):
            result = s.run_experiment(0, 8)
        self.assertGreater(result['rejected_batches'], 0)
        self.assertEqual(result['final']['world_tick'], 8)
        self.assertEqual([r['tick'] for r in result['trace']], list(range(1, 9)))
        self.assertTrue(all(i['extinction_tick'] is not None for i in result['final']['institutions'].values()))
        self.assertTrue(all(len(r['sites']) == 4 for r in result['trace']))
        self.assertEqual(len(result['final']['individuals']), 24)

    def test_common_menu_can_choose_different_policy(self):
        chosen = {v['decision']['selected_policy'] for t in self.sample['trace']
                  for v in t['sites'].values() if v['decision']}
        self.assertEqual(chosen, {'care_first', 'production_first'})

    def test_optional_migration_and_mutation(self):
        result = s.run_experiment(1, 30, migration=True, mutation_probability=1)
        self.assertEqual(result['final']['world_tick'], 30)
        self.assertGreater(sum(i['mutations'] for i in result['final']['institutions'].values()), 0)
        self.assertTrue(all(sum(v.values()) == 10 for v in result['final']['holdings'].values()))

    def test_migration_commits_and_keeps_issuer_claims(self):
        original = s.initialize
        def stocked(*args, **kwargs):
            sim, auth, shares = original(*args, **kwargs)
            for site, stock in sim.world.sites.items():
                stock.food = 5000 if site == 'S1' else 1000
            # Set up a different initial scenario before the first action.
            sim.world.initial_biology = sum(v.food + v.biomass for v in sim.world.sites.values())
            return sim, auth, shares
        with patch.object(s, 'initialize', stocked):
            r = s.run_experiment(0, 10, migration=True)
        moves = [m for row in r['trace'] for m in row['migration']]
        self.assertGreater(len(moves), 0)
        self.assertEqual(moves[0]['destination'], 'S1')
        self.assertEqual(moves[0]['food_cost'], 1)
        self.assertEqual(moves[0]['labor_cost'], 1)
        self.assertTrue(all(sum(v.values()) == 10 for v in r['final']['holdings'].values()))

    def test_validation(self):
        for kw in ({'horizon': 0}, {'seed': 'bad'}, {'material_weight': -1}, {'mutation_probability': 2}):
            with self.assertRaises(ValueError):
                s.run_experiment(**kw)
