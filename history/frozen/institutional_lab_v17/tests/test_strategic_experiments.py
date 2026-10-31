import copy
import unittest
from unittest.mock import patch

from institutional_lab.strategic_experiments import (
    PANELS, _baseline_parity, _distribution_and_agency, _normalize_absent_layer_metrics, _trajectory_diagnostics,
    activation_checks, design, institution_scenarios, mechanism_scenarios,
    planned_contrasts, regime_rotations, sensitivity_scenarios, summarize_runs,
)


class StrategicDesignTests(unittest.TestCase):
    def test_complete_fixed_menu(self):
        self.assertEqual(PANELS, ('mechanisms', 'institutions', 'sensitivity'))
        self.assertEqual(len(mechanism_scenarios()), 13)
        self.assertEqual(len(institution_scenarios()), 6)
        self.assertEqual(len(sensitivity_scenarios()), 16)
        for panel in PANELS:
            rows = design(panel)
            self.assertEqual(len(rows), len({row['condition_id'] for row in rows}))
            self.assertEqual({row['environment'] for row in rows},
                             {'abundant', 'constrained', 'scarce'})

    def test_fixed_controls_and_no_inactive_raid_probability_sweep(self):
        menus = dict(mechanism_scenarios())
        self.assertEqual(menus['no_opportunity_cost'], {'opportunity_cost_weight': 0.})
        self.assertEqual(menus['cheap_talk'], {'treaty_mode': 'cheap_talk'})
        self.assertEqual(menus['no_treaties'], {'treaty_mode': 'none'})
        self.assertFalse(menus['disabled_v06']['strategic_enabled'])
        for _, overrides in sensitivity_scenarios():
            self.assertNotIn('raid_probability', overrides)
        sensitivity = dict(sensitivity_scenarios())
        self.assertEqual(sensitivity['short_treaty_valuation']['security_horizon'], 1)
        self.assertEqual(sensitivity['long_treaty_valuation']['security_horizon'], 5)
        for name in ('high_loot_opportunity', 'high_loot_no_authorization',
                     'high_loot_no_treaties', 'high_loot_cheap_talk',
                     'high_loot_no_policy_learning'):
            self.assertEqual(sensitivity[name]['raid_loot_cap'], 36)

    def test_historical_engine_is_explicit(self):
        for row in design():
            self.assertEqual(row['engine'], 'v05' if row['scenario'] == 'legacy_v05' else 'v06')

    def test_regime_assignments_are_counterbalanced(self):
        for position in range(3):
            self.assertEqual(len({rotation[position] for rotation in regime_rotations()}), 3)

    def test_invalid_panel_rejected(self):
        with self.assertRaises(ValueError):
            design('ecology')


class StrategicSummaryTests(unittest.TestCase):
    def cells(self):
        return [dict(condition_id='abundant/' + scenario, environment='abundant', scenario=scenario)
                for scenario in ('reference', 'intervention')]

    def rows(self):
        return [dict(condition_id=cell['condition_id'], seed=seed, rotation=rotation,
                     initial_state_hash=str(seed), metrics={'population': seed + rotation + offset})
                for offset, cell in enumerate(self.cells()) for seed in range(3) for rotation in range(3)]

    def test_rotations_are_not_replicates(self):
        result = summarize_runs(self.rows(), design_rows=self.cells(), rotations=3,
                                metrics=('population',))
        self.assertEqual(result['paired_comparisons'][0]['seed_blocks'], 3)
        self.assertEqual(result['paired_comparisons'][0]['mean_difference'], 1.)
        self.assertEqual(len(result['seed_blocks']), 6)

    def test_missing_assignment_drops_entire_metric_block(self):
        rows = self.rows()
        rows[-1]['metrics']['population'] = None
        comparison = summarize_runs(rows, design_rows=self.cells(), rotations=3,
                                    metrics=('population',))['paired_comparisons'][0]
        self.assertEqual(comparison['seed_blocks'], 2)
        self.assertEqual(comparison['missing_seed_blocks'], 1)

    def test_incomplete_rotations_and_changed_founders_rejected(self):
        for mutation in ('remove', 'hash'):
            rows = self.rows()
            if mutation == 'remove':
                rows.pop()
            else:
                rows[-1]['initial_state_hash'] = 'changed'
            with self.assertRaises(ValueError):
                summarize_runs(rows, design_rows=self.cells(), rotations=3, metrics=('population',))

    def test_extinction_is_defined_zero(self):
        rows = self.rows()
        for row in rows:
            if row['condition_id'].endswith('/intervention'):
                row['metrics']['population'] = 0
        comparison = summarize_runs(rows, design_rows=self.cells(), rotations=3,
                                    metrics=('population',))['paired_comparisons'][0]
        self.assertEqual(comparison['missing_seed_blocks'], 0)
        self.assertEqual(comparison['mean_difference'], -2.)

    def test_planned_contrasts_are_within_seed(self):
        blocks = []
        scenarios = {name for name, _ in sensitivity_scenarios()}
        for environment in ('abundant', 'constrained', 'scarce'):
            for scenario in scenarios:
                for seed in range(3):
                    value = seed + (2 if scenario == 'noisy_signals' else 0)
                    blocks.append(dict(condition_id=environment + '/' + scenario,
                                       seed=seed, metrics={'population': value}))
        rows = planned_contrasts(blocks, 'sensitivity')
        chosen = next(row for row in rows if row['environment'] == 'abundant'
                      and row['contrast'] == 'noisy_minus_noise_free_signals')
        self.assertEqual(chosen['seed_blocks'], 3)
        self.assertEqual(chosen['mean_difference'], 2.)

    def test_legacy_event_counters_zero_but_absent_other_metrics_not_imputed(self):
        rows = [dict(engine='v05', strategic_metrics={}, metrics={'population': 0}),
                dict(engine='v06', strategic_metrics={'treaties_signed': 2},
                     metrics={'strategic.treaties_signed': 2, 'outflow.credit_fee': 3})]
        _normalize_absent_layer_metrics(rows)
        self.assertEqual(rows[0]['metrics']['strategic.treaties_signed'], 0)
        self.assertEqual(rows[0]['metrics']['outflow.credit_fee'], 0)
        self.assertNotIn('population', rows[1]['metrics'])


class StrategicDiagnosticsTests(unittest.TestCase):
    def result(self):
        return dict(config=dict(horizon=3, groups_per_society=1, founders_per_group=1),
            groups=[{}, {}, {}], societies=[{'population': 1}, {'population': 0}, {'population': 0}],
            group_trajectories=[dict(tick=tick, group=group,
                population=int(group == 0), biomass=10, private_food=1, harvest=2,
                own_harvest=2 * tick, raid_loot_in=0)
                for tick in (1, 2, 3) for group in range(3)],
            conflict_events=[dict(event='raid', tick=2, food=4),
                             dict(event='raid', tick=3, food=6)])

    def test_paths_and_half_split_are_explicit(self):
        metrics, path = _trajectory_diagnostics(self.result())
        self.assertEqual(len(path), 3)
        self.assertEqual(metrics['population_time_per_founder'], 1.)
        self.assertEqual(metrics['first_half_raids'], 1)
        self.assertEqual(metrics['second_half_loot'], 6)
        self.assertEqual(metrics['conflict_and_survival'], 1)
        self.assertEqual(metrics['surviving_societies'], 1)

    def test_incomplete_group_trajectory_rejected(self):
        result = self.result()
        result['group_trajectories'].pop()
        with self.assertRaises(ValueError):
            _trajectory_diagnostics(result)

    def test_activation_distinguishes_inactive_and_disabled(self):
        cells = [dict(condition_id='abundant/no_credit', scenario='no_credit')]
        runs = [dict(condition_id=cells[0]['condition_id'], metrics={
            'strategic.credit_issued': 0, 'conflict.raids': 0})]
        rows = activation_checks(runs, cells)
        by_metric = {row['metric']: row for row in rows}
        self.assertEqual(by_metric['strategic.credit_issued']['status'], 'disabled_as_expected')
        self.assertEqual(by_metric['conflict.raids']['status'], 'not_observed')
        runs[0]['metrics']['strategic.credit_issued'] = 1
        with self.assertRaises(RuntimeError):
            activation_checks(runs, cells)

    def test_private_distribution_excludes_dead_and_defines_extinction(self):
        result = dict(individuals=[dict(alive=True, food=0), dict(alive=True, food=10),
                                   dict(alive=False, food=100)])
        metrics, histogram = _distribution_and_agency(result)
        self.assertEqual(metrics['final_private_food_gini'], .5)
        self.assertEqual(metrics['final_private_food_per_living_person'], 5.)
        self.assertEqual(metrics['final_private_food_top_quintile_share'], 1.)
        self.assertEqual(histogram, {0: 1, 10: 1})
        result['individuals'] = []
        metrics, _ = _distribution_and_agency(result)
        self.assertIsNone(metrics['final_private_food_gini'])

    def test_equal_destitution_is_zero_gini_not_defined_food_share(self):
        metrics, _ = _distribution_and_agency(dict(individuals=[dict(alive=True, food=0)]))
        self.assertEqual(metrics['final_private_food_gini'], 0.)
        self.assertIsNone(metrics['final_private_food_top_quintile_share'])

    def test_actual_levies_and_rejections_are_disjoint_partitions(self):
        plan = dict(society=0, bank=1, private={0: 1, 1: 2, 2: 2}, amount=6)
        events = [dict(event='decision', society=0, tick=1, authorized=True, funding=plan,
                       ballots=[dict(pid=0, approve=True), dict(pid=1, approve=False)]),
                  dict(event='funding', tick=1, **plan)]
        events += [dict(event='work_choice', authorized=a, volunteers=v)
                   for a, v in ((False, True), (True, False), (False, False))]
        metrics, _ = _distribution_and_agency(dict(individuals=[], strategic_events=events,
                                                  strategic_metrics={'raid_rejected': 3}))
        self.assertEqual(metrics['agency.private_levy_food'], 5)
        self.assertEqual(metrics['agency.nonvoter_levy_food'], 2)
        self.assertEqual(metrics['agency.dissenting_voter_levy_food'], 2)
        self.assertEqual(metrics['agency.approving_voter_levy_food'], 1)
        for kind in ('institution_only', 'soldiers_only', 'both'):
            self.assertEqual(metrics['agency.raid_rejected_' + kind], 1)

    def test_unmatched_funding_rejected(self):
        with self.assertRaises(ValueError):
            _distribution_and_agency(dict(individuals=[], strategic_events=[dict(
                event='funding', tick=1, society=0, bank=1, private={}, amount=1)]))

    def test_historical_parity_fails_closed(self):
        common = dict(seed=0, rotation=0, initial_state_hash='a', initial_identity_hash='b',
                      ledger={}, conflict_metrics={}, group_conflict=[], societies=[],
                      groups=[], world_trajectory=[])
        rows = [dict(condition_id='abundant/' + name, **copy.deepcopy(common))
                for name in ('legacy_v05', 'disabled_v06')]
        self.assertEqual(_baseline_parity(rows)['matched_worlds'], 1)
        rows[-1]['ledger']['balance'] = 1
        with self.assertRaises(RuntimeError):
            _baseline_parity(rows)


class StrategicRunnerIntegrationTests(unittest.TestCase):
    def test_small_mechanism_panel_is_balanced_and_preserves_v05(self):
        from institutional_lab.strategic_experiments import run_panel
        report = run_panel(panel='mechanisms', seeds=1, horizon=2, workers=1)
        self.assertEqual(report['world_runs'], 39)
        self.assertEqual(len(report['seed_blocks']), 39)
        self.assertEqual(report['legacy_parity']['matched_worlds'], 3)
        self.assertTrue(report['legacy_parity']['exact_legacy_outcomes'])
        self.assertTrue(all(row['ledger']['balance'] == 0 for row in report['runs']))
        self.assertTrue(all(row['approximate_t95'] is None for row in report['paired_comparisons']))
        self.assertTrue(all('exemplar' in row for row in report['runs']))
        self.assertEqual(len(report['provenance']['combined_sha256']), 64)
        self.assertEqual(len(report['design_sha256']), 64)

    def test_source_change_aborts_before_summary(self):
        from institutional_lab.strategic_experiments import run_panel
        with patch('institutional_lab.strategic_experiments.source_provenance',
                   side_effect=[{'version': 1}, {'version': 2}]), patch(
                       'institutional_lab.strategic_experiments._job', return_value={}):
            with self.assertRaisesRegex(RuntimeError, 'source or frozen protocol changed'):
                run_panel(seeds=1, horizon=1)

    def test_invalid_run_dimensions_rejected(self):
        from institutional_lab.strategic_experiments import run_panel
        for name in ('seeds', 'horizon', 'workers'):
            for value in (True, 0, -1, 1.5):
                with self.assertRaises(ValueError):
                    run_panel(**{name: value})

    def test_all_scenario_configs_are_valid(self):
        from institutional_lab.strategic import StrategicConfig
        for panel in PANELS:
            for cell in design(panel):
                if cell['engine'] == 'v06':
                    StrategicConfig(**cell['overrides'])


if __name__ == '__main__':
    unittest.main()
