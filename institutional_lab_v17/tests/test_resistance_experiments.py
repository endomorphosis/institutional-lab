"""Design and analysis tests; smoke runs are not recorded outcome evidence."""
from copy import deepcopy
import json
from dataclasses import asdict
import gzip
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from institutional_lab.resistance_experiments import (
    DEFAULT_HORIZON, DEFAULT_SEEDS, PANELS, _bottom_food, contrasts,
    _digest, _job, _write_new, activation_checks, design, event_metrics,
    configuration, freeze_design, planned_comparisons, postreplacement_diagnostics,
    resistance_diagnostics, run_panel, scenarios, summarize_blocks, validate_freeze,
    write_raw_shards,
)


class ResistanceDesignTests(unittest.TestCase):
    def test_bounded_design_and_balanced_assignment(self):
        self.assertEqual((DEFAULT_SEEDS, DEFAULT_HORIZON), (8, 60))
        self.assertEqual(PANELS, ('extraction', 'collective_action', 'institutions'))
        self.assertEqual([len(scenarios(panel)) for panel in PANELS], [4, 4, 7])
        self.assertEqual(sum(len(design(panel)) * 8 * 3 for panel in PANELS), 1080)
        for panel in PANELS:
            cells = design(panel)
            self.assertEqual(len(cells), len({cell['condition_id'] for cell in cells}))
            self.assertEqual({cell['environment'] for cell in cells}, {'abundant', 'constrained', 'scarce'})
        with self.assertRaises(ValueError):
            design('preferred_winner')

    def test_factorials_independently_cross_parameters(self):
        for panel, names, levels in (
            ('extraction', ('extraction_cap', 'extraction_favoritism'), {(0, 0.), (0, .75), (2, 0.), (2, .75)}),
            ('collective_action', ('resistance_cross_group', 'security_capacity'), {(0., 0), (0., 3), (1., 0), (1., 3)}),
        ):
            arms = scenarios(panel)
            self.assertEqual({tuple(overrides[key] for key in names) for _, overrides in arms}, levels)
            self.assertTrue(all(set(overrides) == set(names) for _, overrides in arms))
            self.assertTrue(all(sum(weights.values()) == 0 for _, weights in contrasts(panel)))

    def test_controls_distinguish_resistance_from_legacy_genetic_expression(self):
        arms = dict(scenarios('institutions'))
        self.assertEqual(arms['resistance_disabled'], {'resistance_enabled': False})
        self.assertEqual(arms['political_social_learning_off'], {'resistance_social_learning': 0.})
        self.assertEqual(arms['zero_voice_preference'], {'constitutional_voice_weight': 0.})
        self.assertEqual(arms['genetic_expression_off'], {'genetic_strength': 0., 'trait_genetic_weight': 0.})
        self.assertEqual(arms['cheap_exit'], {'exit_probability': .1, 'exit_cost': 0})
        self.assertEqual(arms['costly_exit'], {'exit_probability': .1, 'exit_cost': 4})


class ResistanceSummaryTests(unittest.TestCase):
    def cells(self):
        return [dict(condition_id='abundant/' + name, environment='abundant',
                     scenario=name, matching_family='common') for name in ('one', 'two')]

    def rows(self):
        return [dict(condition_id=cell['condition_id'], seed=seed, rotation=rotation,
                     initial_state_hash=str(seed), initial_identity_hash=str(seed),
                     initial_trait_hash=str(seed), initial_political_hash=str(seed),
                     metrics={'population': seed + rotation + offset})
                for offset, cell in enumerate(self.cells()) for seed in range(2) for rotation in range(3)]

    def test_rotation_average_not_pseudoreplicated(self):
        result = summarize_blocks(self.rows(), self.cells())
        self.assertEqual(result['independent_seed_ids'], [0, 1])
        self.assertEqual(len(result['seed_blocks']), 4)
        self.assertEqual(result['seed_blocks'][0]['metrics']['population'], 1.)

    def test_initial_political_mismatch_and_missing_are_rejected(self):
        for missing in (False, True):
            rows = self.rows()
            if missing:
                rows[-1].pop('initial_political_hash')
            else:
                rows[-1]['initial_political_hash'] = 'unmatched'
            with self.assertRaises(ValueError):
                summarize_blocks(rows, self.cells())

    def test_missing_rotation_and_nonfinite_metrics_are_rejected(self):
        rows = self.rows()
        with self.assertRaises(ValueError):
            summarize_blocks(rows[:-1], self.cells())
        for value in (float('nan'), float('inf'), True, '0'):
            rows[-1]['metrics']['population'] = value
            with self.assertRaises(ValueError):
                summarize_blocks(rows, self.cells())

    def test_null_means_preserved_but_population_floor_is_defined(self):
        rows = self.rows()
        rows[-1]['metrics']['population'] = None
        result = summarize_blocks(rows, self.cells())
        self.assertEqual(sum(block['metrics']['population'] is None for block in result['seed_blocks']), 1)
        rows[-1]['metrics']['population'] = 0
        self.assertFalse(any(block['metrics']['population'] is None
                             for block in summarize_blocks(rows, self.cells())['seed_blocks']))

    def test_bottom_quintile_extinction_is_not_zero_food(self):
        self.assertIsNone(_bottom_food([]))
        self.assertIsNone(_bottom_food([{'alive': False, 'food': 4}]))
        self.assertEqual(_bottom_food([{'alive': True, 'food': 0}]), 0)
        self.assertEqual(_bottom_food([{'alive': True, 'food': value} for value in range(10)]), .5)

    def test_factorial_main_effect_and_interaction_use_seed_contrasts(self):
        blocks = []
        for cell in design('extraction'):
            cap = cell['overrides']['extraction_cap'] / 2
            favored = cell['overrides']['extraction_favoritism'] / .75
            for seed in range(3):
                blocks.append(dict(condition_id=cell['condition_id'], seed=seed,
                    metrics={'population': seed + 2 * cap + 3 * favored + 4 * cap * favored}))
        rows = planned_comparisons(blocks, 'extraction')
        expected = {'extraction_main': 4., 'favoritism_main': 5.,
                    'extraction_x_favoritism': 4.,
                    'extraction_when_favoritism_off': 2.,
                    'extraction_when_favoritism_on': 6.,
                    'favoritism_when_extraction_on': 7.}
        self.assertEqual(len(rows), 18)
        for row in rows:
            self.assertEqual(row['mean_difference'], expected[row['contrast']])
            self.assertEqual(row['seed_blocks'], 3)
            self.assertEqual(row['missing_seed_blocks'], 0)

    def test_missing_factorial_cell_drops_complete_seed_for_that_contrast(self):
        blocks = [dict(condition_id=cell['condition_id'], seed=seed,
                       metrics={'population': float(seed)})
                  for cell in design('collective_action') for seed in range(3)]
        blocks[0]['metrics']['population'] = None
        rows = planned_comparisons(blocks, 'collective_action')
        first = next(row for row in rows if row['environment'] == 'abundant' and
                     row['contrast'] == 'coordination_x_security')
        self.assertEqual(first['missing_seed_blocks'], 1)
        self.assertEqual(first['seed_blocks'], 2)


class ResistanceEventAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from institutional_lab.resistance import ResistanceConfig, run
        cls.report = run(97, ResistanceConfig(horizon=3, trace=True))

    def test_independent_event_recount_matches_engine_and_paid_ledger(self):
        metrics = resistance_diagnostics(self.report)
        self.assertEqual(metrics['resistance.participations'], self.report['resistance_metrics']['participations'])
        self.assertEqual(metrics['resistance.extraction_food'], self.report['resistance_metrics']['extraction_food'])
        self.assertGreater(metrics['resistance.active_resident_ticks'], 0)

    def test_full_collective_payoff_masquerading_as_marginal_payoff_is_rejected(self):
        report = deepcopy(self.report)
        event = next(event for event in report['resistance_events'] if event['event'] == 'participation')
        event['net'] += 1.
        with self.assertRaisesRegex(ValueError, 'marginal incentive'):
            resistance_diagnostics(report)

    def test_counter_only_success_and_missing_snapshot_are_rejected(self):
        report = deepcopy(self.report)
        report['resistance_metrics']['replacements'] += 1
        with self.assertRaisesRegex(ValueError, 'event/counter'):
            resistance_diagnostics(report)
        report = deepcopy(self.report)
        report['resistance_trajectories'].pop()
        with self.assertRaisesRegex(ValueError, 'post-political snapshot'):
            resistance_diagnostics(report)

    def test_false_zero_grievance_at_extinction_is_rejected(self):
        report = deepcopy(self.report)
        report['resistance_trajectories'][-1].update(population=0, grievance_mean=0., resistance_norm_mean=None)
        with self.assertRaisesRegex(ValueError, 'null exactly at extinction'):
            resistance_diagnostics(report)

    def test_disabled_layer_has_undefined_grievance_not_invented_contentment(self):
        cell = next(cell for cell in design('institutions') if cell['condition_id'] == 'abundant/resistance_disabled')
        row = _job((cell, 97, 0, 2))
        self.assertIsNone(row['metrics']['resistance.grievance_exposure'])
        self.assertEqual(row['metrics']['resistance.active_resident_ticks'], 0)
        self.assertEqual(row['metrics']['resistance.participation_opportunities'], 0)
        self.assertFalse(row['resistance_events'])
        activation_checks([row], [cell])

    def test_new_political_learning_control_retains_observations_but_no_peer_change(self):
        cell = next(cell for cell in design('institutions') if cell['condition_id'] == 'abundant/political_social_learning_off')
        row = _job((cell, 97, 0, 2))
        self.assertGreater(row['metrics']['resistance.political_learning_observations'], 0)
        self.assertEqual(row['metrics']['resistance.horizontal_norm_change_l1'], 0)
        self.assertEqual(row['metrics']['resistance.peer_grievance_change_l1'], 0)
        activation_checks([row], [cell])

    def test_selected_event_followup_censors_next_replacement_and_horizon(self):
        path = [dict(tick=tick, society=0, initial_regime='hereditary', population=10 - tick,
            private_food=20, food_consumed=2 * tick, maintenance_need=3 * tick,
            last_extraction=1, last_security=0, last_concession=0) for tick in range(1, 5)]
        events = [dict(event='replacement', installed=True, tick=tick, society=0,
            old_regime='hereditary', regime='resident_vote', controller=tick, elite_capture=False)
            for tick in (1, 3)]
        result = dict(config={'horizon': 4}, resistance_events=events, resistance_trajectories=path)
        rows = postreplacement_diagnostics(result)
        self.assertEqual([row['observed_followup_ticks'] for row in rows], [1, 1])
        self.assertEqual([row['censored_by_next_replacement'] for row in rows], [True, False])
        self.assertEqual(rows[0]['followup_food_consumed'], 2)
        result['resistance_events'] = []
        self.assertEqual(postreplacement_diagnostics(result), [])


class ResistanceFreezeTests(unittest.TestCase):
    def test_freeze_roundtrip_config_hashes_and_tamper_detection(self):
        with patch('institutional_lab.resistance_experiments.source_provenance', return_value={'test': 'stable'}):
            freeze = json.loads(json.dumps(freeze_design(seeds=2, horizon=2)))
            self.assertTrue(validate_freeze(freeze))
            self.assertEqual(freeze['world_runs'], 270)
            freeze['horizon'] = 3
            with self.assertRaisesRegex(ValueError, 'hash mismatch'):
                validate_freeze(freeze)
            freeze['freeze_sha256'] = _digest({key: value for key, value in freeze.items() if key != 'freeze_sha256'})
            with self.assertRaisesRegex(ValueError, 'declared protocol'):
                validate_freeze(freeze)

    def test_source_change_during_panel_is_fatal_before_any_summary(self):
        with patch('institutional_lab.resistance_experiments.source_provenance', side_effect=[{'version': 1}, {'version': 2}]), \
             patch('institutional_lab.resistance_experiments._job', side_effect=lambda job: dict(
                condition_id=job[0]['condition_id'], config=asdict(configuration(job[0], job[3])),
                ledger={'balance': 0})):
            with self.assertRaisesRegex(RuntimeError, 'source changed'):
                run_panel(panel='extraction', seeds=1, horizon=1)

    def test_existing_artifact_never_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'resistance_v08_test.json'
            _write_new(path, b'original')
            with self.assertRaises(FileExistsError):
                _write_new(path, b'replacement')
            self.assertEqual(path.read_bytes(), b'original')

    def test_streaming_keeps_raw_worlds_once_and_compact_summary_records(self):
        def fake(job):
            cell, seed, rotation, horizon = job
            return dict(condition_id=cell['condition_id'], seed=seed, rotation=rotation,
                initial_state_hash=str(seed), initial_identity_hash=str(seed),
                initial_trait_hash=str(seed), initial_political_hash=str(seed),
                config=asdict(configuration(cell, horizon)), ledger={'balance': 0},
                metrics={'population': 5, 'resistance.extraction_food': 0,
                         'coevolution.genetic_expression_l1': 0},
                resistance_events=[], resistance_trajectories=[], political_states={},
                initial_political_states={})
        with tempfile.TemporaryDirectory() as directory, \
             patch('institutional_lab.resistance_experiments._job', side_effect=fake):
            report = run_panel(panel='institutions', seeds=1, horizon=1, raw_output_dir=directory)
            self.assertEqual(report['world_runs'], 63)
            self.assertEqual(len(report['raw_shards']), 3)
            self.assertTrue(all('resistance_events' not in row for row in report['runs']))
            keys = []
            for shard in report['raw_shards']:
                raw = json.loads(gzip.decompress((Path(directory) / shard['filename']).read_bytes()))
                self.assertTrue(all('resistance_events' in row for row in raw['runs']))
                keys.extend((row['condition_id'], row['seed'], row['rotation']) for row in raw['runs'])
            self.assertEqual(len(keys), 63)
            self.assertEqual(len(set(keys)), 63)

    def test_raw_byte_bound_splits_deterministically_without_omission(self):
        runs = [dict(condition_id='abundant/scenario', seed=97, rotation=index,
            blob=''.join(hashlib.sha256(f'{index}:{j}'.encode()).hexdigest() for j in range(100)))
            for index in range(4)]
        report = dict(panel='test', provenance={}, freeze_sha256='test', horizon=1,
                      world_runs=4, runs=runs)
        with tempfile.TemporaryDirectory() as first, tempfile.TemporaryDirectory() as second:
            a = write_raw_shards(report, first, max_bytes=4000)
            b = write_raw_shards(report, second, max_bytes=4000)
            self.assertEqual(a, b)
            self.assertEqual(sum(shard['world_runs'] for shard in a), 4)
            self.assertTrue(all(shard['compressed_bytes'] <= 4000 for shard in a))
            self.assertEqual(sorted(row['rotation'] for shard in a for row in shard['runs']), list(range(4)))


if __name__ == '__main__':
    unittest.main()
