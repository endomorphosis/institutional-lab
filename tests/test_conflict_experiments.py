import unittest

from institutional_lab.conflict_experiments import (
    design, mechanism_scenarios, regime_rotations, role_rotation, summarize_runs,
)


class ConflictDesignTests(unittest.TestCase):
    def test_resource3_and_complete_scenarios(self):
        cells = design()
        self.assertEqual(len(cells), 3 * len(mechanism_scenarios()))
        self.assertEqual(len({c['condition_id'] for c in cells}), len(cells))
        self.assertEqual({c['environment'] for c in cells}, {'abundant', 'constrained', 'scarce'})

    def test_all_identity_weights_are_explicit_and_matched(self):
        selected = dict(mechanism_scenarios())
        for name in ('ancestry_focused', 'ideology_focused', 'organization_focused'):
            self.assertEqual(sum(selected[name].values()), 1.)
        self.assertEqual(selected['no_identity_bias'], dict(
            ancestry_bias=0., ideology_bias=0., organization_bias=0.))

    def test_controls_present(self):
        selected = dict(mechanism_scenarios())
        self.assertEqual(selected['no_theft']['theft_probability'], 0.)
        self.assertEqual(selected['no_raids']['raid_probability'], 0.)
        self.assertEqual(selected['demilitarized']['defense_investment'], 0)
        self.assertEqual(selected['no_attack_costs'], dict(theft_cost=0, raid_cost=0))
        self.assertFalse(selected['disabled_v04']['conflict_enabled'])

    def test_role_assignments_counterbalanced_independently_of_labels(self):
        rotations = [role_rotation((0., 1., 1.), i) for i in range(3)]
        for position in range(3):
            self.assertEqual(sum(r[position] == 0 for r in rotations), 1)
        self.assertEqual(len(design('ecology')), 24)

    def test_institution_positions_counterbalanced(self):
        for position in range(3):
            self.assertEqual(len({r[position] for r in regime_rotations()}), 3)
        self.assertEqual(len(design('institutions')), 12)


class ConflictSummaryTests(unittest.TestCase):
    cells = [dict(condition_id='abundant/' + scenario, environment='abundant', scenario=scenario)
             for scenario in ('reference', 'intervention')]

    def rows(self):
        return [dict(condition_id=cell['condition_id'], seed=seed, rotation=rotation,
                     initial_state_hash=str(seed), metrics={'population': 10 + rotation + offset})
                for offset, cell in enumerate(self.cells) for seed in range(3) for rotation in range(3)]

    def summarize(self, rows):
        return summarize_runs(rows, design_rows=self.cells, rotations=3, metrics=('population',))

    def test_seed_is_independent_unit(self):
        summary = self.summarize(self.rows())
        self.assertEqual(len(summary['seed_blocks']), 6)
        comparison = summary['paired_comparisons'][0]
        self.assertEqual(comparison['seed_blocks'], 3)
        self.assertEqual(comparison['mean_difference'], 1.)
        self.assertEqual(comparison['approximate_t95'], [1., 1.])

    def test_missing_rotation_rejected(self):
        with self.assertRaises(ValueError):
            self.summarize(self.rows()[:-1])

    def test_duplicate_rotation_rejected(self):
        rows = self.rows()
        rows[1]['rotation'] = 0
        with self.assertRaises(ValueError):
            self.summarize(rows)

    def test_missing_seed_block_rejected(self):
        with self.assertRaises(ValueError):
            self.summarize(self.rows()[:-3])

    def test_matching_enforced_across_scenarios(self):
        rows = self.rows()
        rows[-1]['initial_state_hash'] = 'different'
        with self.assertRaises(ValueError):
            self.summarize(rows)

    def test_missing_metric_drops_seed_not_one_rotation(self):
        rows = self.rows()
        rows[0]['metrics']['population'] = None
        result = self.summarize(rows)['paired_comparisons'][0]
        self.assertEqual(result['seed_blocks'], 2)
        self.assertEqual(result['missing_seed_blocks'], 1)

    def test_extinction_zero_retained(self):
        rows = self.rows()
        for row in rows:
            if row['condition_id'].endswith('intervention'):
                row['metrics']['population'] = 0
        result = self.summarize(rows)['paired_comparisons'][0]
        self.assertEqual(result['seed_blocks'], 3)
        self.assertEqual(result['mean_difference'], -11.)

    def test_invalid_panel(self):
        with self.assertRaises(ValueError):
            design('unknown')


class ConflictRunnerIntegrationTests(unittest.TestCase):
    def test_disabled_costs_are_defined_zero_not_missing(self):
        from institutional_lab.conflict_experiments import _job
        cell = next(c for c in design() if c['condition_id'] == 'abundant/disabled_v04')
        row = _job((cell, 0, 0, 3, 'mechanisms'))
        self.assertEqual(row['ledger']['balance'], 0)
        self.assertEqual(row['metrics']['outflow.conflict_defense'], 0)
        self.assertEqual(row['metrics']['outflow.conflict_theft'], 0)
        self.assertEqual(sum(row['conflict_metrics'].values()), 0)

    def test_ecology_assignments_preserve_founders_and_retain_supply(self):
        from institutional_lab.conflict_experiments import _job
        cell = design('ecology')[0]
        rows = [_job((cell, 0, rotation, 3, 'ecology')) for rotation in range(3)]
        self.assertEqual(len({r['initial_state_hash'] for r in rows}), 1)
        for rotation, row in enumerate(rows):
            self.assertEqual(row['designated_raider_site'], rotation)
            self.assertEqual(row['metrics']['raider.own_harvest'], 0)
            self.assertGreater(row['metrics']['producers.own_harvest'], 0)
            self.assertEqual(len(row['role_trajectory']), 3)
            self.assertEqual(row['ledger']['balance'], 0)
            self.assertEqual(row['conflict_metrics']['aid_food'], 0)

    def test_prey_supply_removal_is_actual_not_just_label(self):
        from institutional_lab.conflict_experiments import _job
        cell = next(c for c in design('ecology')
                    if c['condition_id'] == 'abundant/prey_production_disabled')
        row = _job((cell, 0, 0, 3, 'ecology'))
        self.assertEqual(row['metrics']['raider.own_harvest'], 0)
        self.assertEqual(row['metrics']['producers.own_harvest'], 0)
        self.assertEqual(row['ledger']['balance'], 0)

    def test_complete_small_panel_uses_seed_not_assignments(self):
        from institutional_lab.conflict_experiments import run_panel
        report = run_panel(panel='institutions', seeds=1, horizon=2, workers=1)
        self.assertEqual(report['world_runs'], 36)
        self.assertEqual(len(report['seed_blocks']), 12)
        self.assertTrue(all(r['seed_blocks'] == 1 for r in report['initial_regime_comparisons']))
        self.assertTrue(all(r['approximate_t95'] is None for r in report['initial_regime_comparisons']))
        self.assertEqual(len(report['provenance']['combined_sha256']), 64)


if __name__ == '__main__':
    unittest.main()
