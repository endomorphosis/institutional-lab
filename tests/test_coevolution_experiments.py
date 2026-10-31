import copy
import unittest

from institutional_lab.coevolution_experiments import (
    DEFAULT_HORIZON, DEFAULT_SEEDS, PANELS, _job, activation_checks,
    competition_scenarios, design, institution_scenarios, institution_summary,
    introduction_diagnostics, introduction_scenarios, paired_statistics,
    planned_comparisons, regime_rotations, run_panel, summarize_blocks,
    validate_introduction_matching,
)


class CoevolutionDesignTests(unittest.TestCase):
    def test_fixed_menu_and_balancing(self):
        self.assertEqual(PANELS, ('competition', 'introductions', 'institutions'))
        self.assertEqual((DEFAULT_SEEDS, DEFAULT_HORIZON), (8, 90))
        self.assertEqual(len(competition_scenarios()), 5)
        self.assertEqual(len(introduction_scenarios()), 12)
        self.assertEqual(len(institution_scenarios()), 6)
        self.assertEqual(sum(len(design(panel)) * 3 * 8 for panel in PANELS), 1656)
        for panel in PANELS:
            cells = design(panel)
            self.assertEqual(len(cells), len({cell['condition_id'] for cell in cells}))
            self.assertEqual({cell['environment'] for cell in cells}, {'abundant', 'constrained', 'scarce'})
        for position in range(3):
            self.assertEqual(len({assignment[position] for assignment in regime_rotations()}), 3)
        with self.assertRaises(ValueError):
            design('invented')

    def test_controls_keep_channels_distinct(self):
        arms = dict(competition_scenarios())
        self.assertEqual(arms['zero_genetic_expression'], dict(genetic_strength=0., trait_genetic_weight=0.))
        self.assertEqual(arms['zero_horizontal_cultural_learning']['attitude_learning'], 0.)
        self.assertNotIn('trait_cultural_weight', arms['zero_genetic_expression'])
        self.assertNotIn('trait_mutation', arms['zero_horizontal_cultural_learning'])
        self.assertNotIn('institutional_learning', arms['zero_horizontal_cultural_learning'])
        self.assertEqual(arms['both_zero'], arms['zero_genetic_expression'] | arms['zero_horizontal_cultural_learning'])

    def test_reciprocal_rare_alleles_have_same_locus_neutral_baselines(self):
        arms = dict(introduction_scenarios())
        for trait in ('help', 'hostility'):
            for mutant, neutral in ((f'rare_{trait}_allele', f'neutral_{trait}_marker'),
                                    (f'rare_low_{trait}_allele', f'neutral_high_{trait}_marker')):
                a, b = arms[mutant], arms[neutral]
                self.assertEqual(a['locus'], b['locus'])
                self.assertEqual(a['resident_value'], b['resident_value'])
                self.assertEqual(b['resident_value'], b['value'])
                self.assertNotEqual(a['value'], b['value'])
        self.assertEqual(arms['rare_cultural_bias']['attitudes'], (.75, .75, .5))
        self.assertEqual(arms['rare_low_cultural_bias']['attitudes'], (.25, .25, .5))

    def test_exit_and_incentive_robustness_not_only_blocked_exit(self):
        arms = dict(institution_scenarios())
        self.assertEqual(arms['cheap_exit'], dict(exit_probability=.1, exit_cost=0))
        self.assertEqual(arms['costly_exit'], dict(exit_probability=.1, exit_cost=4))
        self.assertEqual(arms['short_owner_horizon']['ownership_horizon'], .2)
        self.assertEqual(arms['weak_accountability']['accountability'], .1)
        self.assertEqual(arms['strong_accountability']['accountability'], .9)


class CoevolutionSummaryTests(unittest.TestCase):
    def cells(self):
        return [dict(condition_id='abundant/' + name, environment='abundant',
                     scenario=name, matching_family='same') for name in ('reference', 'mutant')]

    def rows(self):
        return [dict(condition_id=cell['condition_id'], seed=seed, rotation=rotation,
                     initial_state_hash=str(seed), initial_identity_hash=str(seed), initial_trait_hash=str(seed),
                     metrics={'population': seed + rotation + offset})
                for offset, cell in enumerate(self.cells()) for seed in range(3) for rotation in range(3)]

    def test_average_inside_seed_not_correlated_rotation_replicates(self):
        summary = summarize_blocks(self.rows(), self.cells())
        self.assertEqual(summary['independent_seed_ids'], [0, 1, 2])
        self.assertEqual(len(summary['seed_blocks']), 6)
        self.assertEqual(summary['seed_blocks'][0]['metrics']['population'], 2.)

    def test_missing_metric_drops_full_seed_but_extinction_is_defined_zero(self):
        rows = self.rows()
        rows[-1]['metrics']['population'] = None
        summary = summarize_blocks(rows, self.cells())
        self.assertEqual(sum(block['metrics']['population'] is None for block in summary['seed_blocks']), 1)
        rows[-1]['metrics']['population'] = 0
        summary = summarize_blocks(rows, self.cells())
        self.assertFalse(any(block['metrics']['population'] is None for block in summary['seed_blocks']))

    def test_invalid_crossed_design_or_hash_fails_loudly(self):
        for issue in ('missing_rotation', 'duplicate', 'seed_mismatch', 'physical', 'identity', 'trait'):
            rows = self.rows()
            if issue == 'missing_rotation':
                rows.pop()
            elif issue == 'duplicate':
                rows.append(copy.deepcopy(rows[-1]))
            elif issue == 'seed_mismatch':
                rows[-1]['seed'] = 20
            else:
                field = {'physical': 'initial_state_hash', 'identity': 'initial_identity_hash',
                         'trait': 'initial_trait_hash'}[issue]
                rows[-1][field] = 'unmatched'
            with self.assertRaises(ValueError, msg=issue):
                summarize_blocks(rows, self.cells())

    def test_resident_trait_background_can_differ_only_between_declared_families(self):
        cells, rows = self.cells(), self.rows()
        cells[1]['matching_family'] = 'other_background'
        for row in rows:
            if row['condition_id'] == cells[1]['condition_id']:
                row['initial_trait_hash'] += ':other'
        summarize_blocks(rows, cells)

    def test_nonfinite_and_nonnumeric_metrics_rejected(self):
        for value in (float('nan'), float('inf'), True, '0'):
            rows = self.rows()
            rows[-1]['metrics']['population'] = value
            with self.assertRaises(ValueError):
                summarize_blocks(rows, self.cells())

    def test_missing_statistics_and_single_seed_not_fake_precision(self):
        self.assertEqual(paired_statistics([None, None], 2)['missing_seed_blocks'], 2)
        self.assertIsNone(paired_statistics([1.], 1)['approximate_t95'])
        stats = paired_statistics([1., None, 3.], 3)
        self.assertEqual(stats['seed_blocks'], 2)
        self.assertEqual(stats['mean_difference'], 2.)
        self.assertEqual(stats['missing_seed_blocks'], 1)

    def test_invasion_contrasts_use_named_neutral_within_seed(self):
        blocks = [dict(condition_id=cell['condition_id'], seed=seed,
                       metrics={'population': seed + int(cell['scenario'].startswith('rare_'))})
                  for cell in design('introductions') for seed in range(3)]
        rows = planned_comparisons(blocks, 'introductions')
        self.assertEqual(len(rows), 18)
        self.assertTrue(all(row['seed_blocks'] == 3 and row['mean_difference'] == 1 for row in rows))
        self.assertTrue(all(row['baseline'].startswith('neutral_') for row in rows))

    def test_initial_regime_levels_include_all_three(self):
        blocks = [dict(condition_id='abundant/reference', seed=seed, metrics={
            'regime.' + regime + '.population': seed + i for i, regime in enumerate(regime_rotations()[0])})
                  for seed in range(3)]
        summary = institution_summary(blocks)
        self.assertEqual(len(summary['initial_regime_levels']), 3)
        self.assertEqual(len(summary['initial_regime_comparisons']), 2)
        self.assertTrue(all(row['seed_blocks'] == 3 for row in summary['initial_regime_comparisons']))


class CoevolutionIntroductionTests(unittest.TestCase):
    def report(self, channel='genetic'):
        return dict(config={'horizon': 2}, introductions=[dict(pid=0, label='focal', tick=0, channel=channel)],
            introduction_trajectories=[dict(label='focal', tick=tick, population=36,
                marker_mass=mass, marker_frequency=mass / 36,
                focal_group_population=6, focal_group_marker_mass=mass,
                focal_group_marker_frequency=mass / 6,
                origin_offspring=tick, origin_matured_offspring=0)
                for tick, mass in enumerate((1, 2, 3))])

    def test_local_vs_global_rarity_and_right_censoring(self):
        metrics, path = introduction_diagnostics(self.report(), 0)
        self.assertEqual(metrics['introduction_initial_global_frequency'], 1 / 36)
        self.assertEqual(metrics['introduction_initial_local_frequency'], 1 / 6)
        self.assertEqual(metrics['introduction_fate_right_censored'], 1)
        self.assertEqual(metrics['introduction_mass_time'], 5)
        self.assertEqual(metrics['introduction_origin_offspring'], 2)

    def test_zero_mass_at_world_extinction_is_not_fixation_or_selective_loss(self):
        report = self.report()
        row = report['introduction_trajectories'][-1]
        row.update(population=0, marker_mass=0, marker_frequency=None,
                   focal_group_population=0, focal_group_marker_mass=0, focal_group_marker_frequency=None)
        metrics, _ = introduction_diagnostics(report, 0)
        self.assertEqual(metrics['introduction_fate_world_extinction'], 1)
        self.assertEqual(metrics['introduction_fate_loss'], 0)
        self.assertEqual(metrics['introduction_fate_fixation'], 0)
        self.assertIsNone(metrics['introduction_final_frequency'])

    def test_prior_loss_remains_loss_if_world_later_extinct(self):
        report = self.report()
        report['introduction_trajectories'][1].update(marker_mass=0, marker_frequency=0., focal_group_marker_mass=0, focal_group_marker_frequency=0.)
        report['introduction_trajectories'][2].update(population=0, marker_mass=0, marker_frequency=None, focal_group_population=0, focal_group_marker_mass=0, focal_group_marker_frequency=None)
        metrics, _ = introduction_diagnostics(report, 0)
        self.assertEqual(metrics['introduction_fate_loss'], 1)
        self.assertEqual(metrics['introduction_world_extinct'], 1)

    def test_positive_fractional_cultural_mass_is_not_rounded_to_loss(self):
        report = self.report('cultural')
        report['introduction_trajectories'][-1].update(marker_mass=1e-40, marker_frequency=1e-40 / 36, focal_group_marker_mass=1e-40, focal_group_marker_frequency=1e-40 / 6)
        metrics, _ = introduction_diagnostics(report, 0)
        self.assertEqual(metrics['introduction_fate_right_censored'], 1)
        self.assertEqual(metrics['introduction_final_positive_mass'], 1)

    def test_missing_tick_and_false_frequency_rejected(self):
        for issue in ('tick', 'frequency', 'fractional_gene'):
            report = self.report()
            if issue == 'tick':
                report['introduction_trajectories'].pop()
            elif issue == 'frequency':
                report['introduction_trajectories'][-1]['marker_frequency'] = 1.
            else:
                report['introduction_trajectories'][-1].update(marker_mass=.5, marker_frequency=.5 / 36)
            with self.assertRaises(ValueError):
                introduction_diagnostics(report, 0)

    def test_pre_introduction_advantage_is_rejected(self):
        cells = design('introductions')[:2]
        rows = [_job((cell, 0, 0, 1, 'introductions')) for cell in cells]
        self.assertTrue(validate_introduction_matching(rows, cells)['pre_introduction_states_equal'])
        rows[1]['introductions'][0]['food'] += 1
        with self.assertRaises(ValueError):
            validate_introduction_matching(rows, cells)

    def test_disabled_channel_activation_fails(self):
        cells = [dict(condition_id='abundant/zero_genetic_expression', scenario='zero_genetic_expression')]
        rows = [dict(condition_id=cells[0]['condition_id'], metrics={
            'coevolution.genetic_expression_l1': 0., 'institutional_adoptions': 0})]
        summary = activation_checks(rows, cells)
        self.assertEqual(summary[0]['status'], 'disabled_as_expected')
        rows[0]['metrics']['coevolution.genetic_expression_l1'] = 1.
        with self.assertRaises(RuntimeError):
            activation_checks(rows, cells)


class CoevolutionRunnerSmokeTests(unittest.TestCase):
    def test_serial_parallel_panels_reproduce_identically(self):
        serial = run_panel(panel='competition', seeds=1, horizon=1, workers=1)
        parallel = run_panel(panel='competition', seeds=1, horizon=1, workers=2)
        self.assertEqual(serial, parallel)

    def test_all_panel_jobs_have_conservation_and_matching_metadata(self):
        for panel in PANELS:
            row = _job((design(panel)[0], 0, 0, 2, panel))
            self.assertEqual(row['ledger']['balance'], 0)
            self.assertTrue(row['initial_trait_hash'])
            self.assertEqual(len(row['world_trajectory']), 2)
            self.assertIn('regime.neo_monarchy.population', row['metrics'])
            if panel == 'introductions':
                self.assertEqual(len(row['marker_trajectory']), 3)
                self.assertEqual(row['metrics']['introduction_initial_local_frequency'], 1 / 6)


if __name__ == '__main__':
    unittest.main()
