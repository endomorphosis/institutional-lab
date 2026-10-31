import copy
import gzip
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from institutional_lab.social_genetics_experiments import (
    DEFAULT_HORIZON, DEFAULT_SEEDS, PANELS, _job, _summary,
    activation_checks, controlled_assays, design, expression_interactions,
    expression_scenarios, focal_founder, freeze_design, introduction_scenarios,
    planned_comparisons, replay_world, retention_protocol,
    social_introduction_diagnostics, source_provenance, validate_accounting, validate_matching,
)
from institutional_lab.conflict_experiments import regime_rotations


class DesignTests(unittest.TestCase):
    def test_prespecified_budget_and_controls(self):
        self.assertEqual((DEFAULT_SEEDS, DEFAULT_HORIZON), (8, 60))
        self.assertEqual(PANELS, ('expression', 'introductions'))
        self.assertEqual(sum(len(design(p)) for p in PANELS) * 8 * 3, 864)
        self.assertEqual(set(dict(expression_scenarios())),
                         {'no_expression', 'individual_only', 'state_only', 'both'})
        for _, overrides in expression_scenarios():
            self.assertEqual(set(overrides), {'social_expression'})
        with self.assertRaises(ValueError):
            design('favorable_only')

    def test_bidirectional_same_locus_neutral_pairs(self):
        specs = dict(introduction_scenarios())
        self.assertEqual(len(specs), 8)
        for locus in ('exploitation', 'resistance'):
            for direction in ('high', 'low'):
                rare = specs[f'rare_{direction}_{locus}']
                neutral = specs[f'neutral_{direction}_{locus}']
                self.assertEqual(rare['locus'], neutral['locus'])
                self.assertEqual(rare['resident_value'], neutral['resident_value'])
                self.assertEqual(neutral['value'], neutral['resident_value'])
                self.assertNotEqual(rare['value'], rare['resident_value'])

    def test_focal_introductions_balance_sites_groups_and_regimes(self):
        groups = []
        for seed in range(8):
            pids = [focal_founder(seed, rotation) for rotation in range(3)]
            sites = [pid // 12 for pid in pids]
            self.assertEqual(set(sites), {0, 1, 2})
            regimes = {regime_rotations()[rotation][site] for rotation, site in enumerate(sites)}
            self.assertEqual(len(regimes), 3)
            groups.extend(pid // 6 for pid in pids)
        self.assertTrue(all(groups.count(group) == 4 for group in range(6)))
        self.assertEqual({focal_founder(seed, 0) % 6 for seed in range(8)}, set(range(6)))

    def test_retention_is_prespecified_compact_and_replayable(self):
        retention = retention_protocol()
        self.assertEqual(retention['max_compressed_part_bytes'], 30_000_000)
        self.assertIn('seed == 0 and rotation == 0', retention['audit_selection'])
        self.assertIn('final seed, rotation 2', retention['replay_selection'])

    def test_freeze_is_content_hashed_and_never_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            freeze = freeze_design(tmp, seeds=1, horizon=2)
            self.assertEqual(freeze['main_world_runs'], 108)
            self.assertEqual(freeze['provenance'], source_provenance())
            with self.assertRaises(FileExistsError):
                freeze_design(tmp, seeds=1, horizon=2)


class AnalysisTests(unittest.TestCase):
    def blocks(self, panel):
        return [dict(condition_id=c['condition_id'], seed=seed,
            metrics={'population': seed + (1 if c['scenario'].startswith('rare_') else 0)})
            for c in design(panel) for seed in range(3)]

    def test_introduction_contrasts_only_same_background_controls(self):
        rows = planned_comparisons(self.blocks('introductions'), 'introductions')
        self.assertEqual(len(rows), 12)
        self.assertTrue(all(r['seed_blocks'] == 3 and r['mean_difference'] == 1 for r in rows))
        self.assertTrue(all(r['baseline'] == r['treatment'].replace('rare_', 'neutral_') for r in rows))

    def test_interactions_use_paired_difference_in_differences(self):
        blocks = self.blocks('expression')
        for row in blocks:
            name = row['condition_id'].split('/')[1]
            row['metrics']['population'] += {'no_expression': 0, 'individual_only': 2,
                                            'state_only': 3, 'both': 9}[name]
        interactions = expression_interactions(blocks)
        self.assertTrue(all(r['mean_difference'] == 4 for r in interactions))
        self.assertTrue(all(r['seed_blocks'] == 3 for r in interactions))

    def test_source_contains_engine_and_statistics_and_design(self):
        names = source_provenance()['files_sha256']
        for name in ('social_genetics.py', 'resistance.py', 'coevolution.py', 'multilevel.py',
                     'stress_experiments.py', 'social_genetics_experiments.py'):
            self.assertIn('institutional_lab/' + name, names)
        self.assertIn('docs/SOCIAL_GENETICS_EXPERIMENTS.md', names)

    def path(self):
        return [dict(tick=tick, population=36, marker_mass=mass,
                     marker_frequency=mass / 36, focal_group_population=6,
                     focal_group_marker_mass=mass, focal_group_marker_frequency=mass / 6, origin_alive=True,
                     origin_offspring=tick, origin_matured_offspring=0)
                for tick, mass in enumerate((1, 2, 3))]

    def test_origin_mass_not_allele_frequency_or_generic_genealogy(self):
        metrics = social_introduction_diagnostics(self.path(), 2)
        self.assertEqual(metrics['introduction_final_mass'], 3)
        self.assertEqual(metrics['introduction_mass_time'], 5)
        self.assertEqual(metrics['introduction_fate_right_censored'], 1)
        self.assertEqual(metrics['introduction_origin_offspring'], 2)

    def test_extinction_is_competing_event_not_fixation(self):
        path = self.path()
        path[-1].update(population=0, marker_mass=0, marker_frequency=None, origin_alive=False,
                        focal_group_population=0, focal_group_marker_mass=0, focal_group_marker_frequency=None)
        metrics = social_introduction_diagnostics(path, 2)
        self.assertEqual(metrics['introduction_fate_world_extinction'], 1)
        self.assertEqual(metrics['introduction_fate_fixation'], 0)
        self.assertIsNone(metrics['introduction_final_frequency'])

    def test_loss_before_world_extinction_remains_loss(self):
        path = self.path()
        path[1].update(marker_mass=0, marker_frequency=0.,
                       focal_group_marker_mass=0, focal_group_marker_frequency=0.)
        path[-1].update(population=0, marker_mass=0, marker_frequency=None, origin_alive=False,
                        focal_group_population=0, focal_group_marker_mass=0, focal_group_marker_frequency=None)
        self.assertEqual(social_introduction_diagnostics(path, 2)['introduction_fate_loss'], 1)

    def test_bad_marker_path_rejected(self):
        for bad in ('missing_tick', 'negative', 'fractional', 'denominator'):
            path = self.path()
            if bad == 'missing_tick':
                path.pop(1)
            elif bad == 'negative':
                path[-1]['marker_mass'] = -1
            elif bad == 'fractional':
                path[-1]['marker_mass'] = .5
            else:
                path[-1]['marker_frequency'] = .999
            with self.assertRaises(ValueError, msg=bad):
                social_introduction_diagnostics(path, 2)

    def test_matching_rejects_social_or_political_background_mismatch(self):
        cells = design('introductions')[:2]
        rows = [dict(condition_id=c['condition_id'], seed=0, rotation=0,
            initial_social_trait_hash='same', initial_political_hash='same',
            introduction=c['introduction'], pre_introduction_hash='same') for c in cells]
        validate_matching(rows, cells)
        for field in ('initial_social_trait_hash', 'initial_political_hash', 'pre_introduction_hash'):
            bad = copy.deepcopy(rows)
            bad[-1][field] = 'unmatched'
            with self.assertRaises(ValueError):
                validate_matching(bad, cells)

    def test_disabled_channel_nonzero_fails(self):
        cells = design('expression')[:1]
        rows = [dict(condition_id=cells[0]['condition_id'], metrics={'social.state_help_food': 1})]
        with self.assertRaises(RuntimeError):
            activation_checks(rows, cells)


class WorldSmokeTests(unittest.TestCase):
    def test_matched_rare_neutral_resources_and_trait_backgrounds(self):
        cells = design('introductions')[:2]
        rows = [_job((cell, 0, 0, 2, 'introductions')) for cell in cells]
        validate_matching(rows, cells)
        self.assertEqual(rows[0]['initial_state_hash'], rows[1]['initial_state_hash'])
        self.assertEqual(rows[0]['initial_trait_hash'], rows[1]['initial_trait_hash'])
        self.assertEqual(rows[0]['focal_pid'], 0)
        self.assertTrue(all(row['ledger']['balance'] == 0 for row in rows))
        self.assertTrue(all(row['metrics']['social.mutations'] == 0 for row in rows))
        self.assertTrue(all(len(row['introduction_path']) == 3 for row in rows))

    def test_retained_accounting_detects_tampered_food_or_allele_ledger(self):
        row = _job((design('expression')[0], 0, 0, 2, 'expression'))
        validate_accounting([row])
        bad = copy.deepcopy(row)
        bad['ledger']['remaining'] += 1
        with self.assertRaises(RuntimeError):
            validate_accounting([bad])
        bad = copy.deepcopy(row)
        bad['social_trait_ledger']['help']['birth_inherited_1'] += 1
        with self.assertRaises(RuntimeError):
            validate_accounting([bad])

    def test_small_crossed_expression_panel_summarizes_without_pseudoreplication(self):
        cells = design('expression')
        rows = [_job((cell, 0, rotation, 1, 'expression'))
                for cell in cells for rotation in range(3)]
        summary = _summary(rows, cells, 'expression', 1, 1, source_provenance())
        self.assertEqual(summary['world_runs'], 36)
        self.assertEqual(len(summary['seed_blocks']), 12)
        self.assertTrue(all(r['seed_blocks'] == 1 for r in summary['paired_comparisons']))
        self.assertTrue(all(r['approximate_t95'] is None for r in summary['paired_comparisons']))

    def test_selected_audit_only_and_exact_serialized_replay(self):
        cell = design('expression')[0]
        row = _job((cell, 1, 2, 2, 'expression'))
        self.assertNotIn('audit', row)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'raw.jsonl.gz'
            with gzip.open(path, 'wt') as handle:
                handle.write(json.dumps(row) + '\n')
            replay = replay_world(path, seed=1, rotation=2,
                condition_id=cell['condition_id'], horizon=2, panel='expression')
            self.assertTrue(replay['exact_match'])

    def test_controlled_false_beard_and_linkage_assays(self):
        result = controlled_assays(seeds=1, observations=8, inheritance_ticks=2)
        self.assertEqual(result['dynamic_world_runs'], 2)
        self.assertEqual(result['fixed_dyad_conditions'], 12)
        self.assertTrue(all(result['checks'].values()))
        self.assertTrue(all(r['mutations'] == 0 for r in result['inheritance']))
        self.assertTrue(all(r['ledger']['balance'] == 0 for r in result['inheritance']))


if __name__ == '__main__':
    unittest.main()
