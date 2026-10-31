"""Integrity and leakage tests for the observed human-game demonstration."""
import copy
import json
import math
from pathlib import Path
import tempfile
import unittest

from empirical.v07 import benchmark as b


class ObservedBenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.manifest = b.load_rows()
        cls.train, cls.test = b.split_games(cls.rows)

    def test_verified_sample_dimensions(self):
        self.assertEqual(len(self.rows), 1120)
        self.assertEqual(len({(r['game'], r['participant']) for r in self.rows}), 224)
        self.assertEqual(len({r['game'] for r in self.rows}), 16)
        self.assertEqual(sum(sum(r[k] for k in b.COUNTS) for r in self.rows), 8960)
        self.assertEqual(sum(r['self_count'] == 8 for r in self.rows), 63)

    def test_source_is_pinned(self):
        self.assertEqual(self.manifest['source_sha256'], b.SOURCE_SHA256)
        self.assertEqual(self.manifest['source_doi'], '10.1371/journal.pone.0165974')
        self.assertEqual(self.manifest['source_license'], 'Creative Commons Attribution 4.0 International')
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            b.normalize_source(b'synthetic,not,the,published,source\n')

    def test_stored_output_recomputes(self):
        expected = json.loads((b.HERE / 'results.json').read_text())
        self.assertEqual(b.run(self.rows, self.manifest), expected)
        self.assertFalse(expected['simulation_parameters_updated'])
        self.assertIn('not independent external validation', expected['warning'])

    def test_checksum_tampering_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'bad.csv'
            path.write_bytes((b.HERE / 'observations.csv').read_bytes() + b'\n')
            with self.assertRaisesRegex(ValueError, 'SHA-256'):
                b.load_rows(path)

    def test_synthetic_label_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'manifest.json'
            manifest = dict(self.manifest, data_kind='synthetic_test_fixture')
            path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, 'observed human'):
                b.load_rows(manifest_path=path)

    def test_manifest_object_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'manifest.json'
            for value in ([], None, 1, 'observed'):
                path.write_text(json.dumps(value))
                with self.subTest(value=value), self.assertRaisesRegex(ValueError, 'JSON object'):
                    b.load_rows(manifest_path=path)

    def test_no_game_or_participant_leakage(self):
        games = lambda rs: {r['game'] for r in rs}
        subjects = lambda rs: {(r['game'], r['participant']) for r in rs}
        self.assertEqual(len(games(self.train)), 12)
        self.assertEqual(len(games(self.test)), 4)
        self.assertFalse(games(self.train) & games(self.test))
        self.assertFalse(subjects(self.train) & subjects(self.test))
        self.assertEqual(games(self.test), {'EG03', 'EI01', 'IG04', 'II02'})
        self.assertEqual(len(self.train), 840)
        self.assertEqual(len(self.test), 280)

    def test_split_is_row_order_invariant(self):
        train, test = b.split_games(list(reversed(self.rows)))
        self.assertEqual({r['game'] for r in train}, {r['game'] for r in self.train})
        self.assertEqual({r['game'] for r in test}, {r['game'] for r in self.test})

    def test_test_outcomes_cannot_change_split_or_parameters(self):
        changed = copy.deepcopy(self.rows)
        test_games = {r['game'] for r in self.test}
        for row in changed:
            if row['game'] in test_games:
                row.update(ingroup_count=0, outgroup_count=0, self_count=8)
        train, test = b.split_games(changed)
        self.assertEqual(train, self.train)
        for contextual in (False, True):
            self.assertEqual(b.fit(train, contextual), b.fit(self.train, contextual))
            model = b.fit(train, contextual)
            self.assertNotEqual(b.score(test, model), b.score(self.test, model))

    def test_probabilities_are_smoothed_and_normalized(self):
        for contextual in (False, True):
            model = b.fit(self.train, contextual)
            for row in self.test:
                values = b.predict(model, row)
                self.assertTrue(all(0 < v < 1 for v in values))
                self.assertAlmostEqual(sum(values), 1)
        self.assertEqual(len(b.fit(self.train, True)['cells']), 30)

    def test_missing_context_uses_train_pool(self):
        model = b.fit(self.train, True)
        row = dict(self.test[0], wave=99)
        self.assertEqual(b.predict(model, row), model['pooled'])

    def test_log_loss_and_brier_from_counts(self):
        row = dict(self.rows[0], ingroup_count=8, outgroup_count=0, self_count=0)
        model = {'cells': {}, 'pooled': (0.5, 0.25, 0.25)}
        result = b.score([row], model)
        self.assertAlmostEqual(result['mean_game_log_loss'], -math.log(0.5))
        self.assertAlmostEqual(result['mean_game_brier'], 0.375)
        self.assertEqual(result['n_games'], 1)

    def test_all_self_not_outgroup_favoritism(self):
        row = dict(self.rows[0], ingroup_count=0, outgroup_count=0, self_count=8)
        summary = b.describe([row])[0]
        self.assertIsNone(summary['ingroup_share_nonself_tokens'])
        self.assertEqual(summary['outgroup_share_all_tokens'], 0)
        self.assertEqual(summary['all_self_waves'], 1)

    def test_invalid_values_rejected(self):
        for change in ({'wave': True}, {'wave': 0}, {'ingroup_count': -1},
                       {'ingroup_count': float('nan')}, {'ingroup_count': 1.0},
                       {'group_condition': 'ethnicity'}, {'starting_status': 'genotype'},
                       {'game': ''}):
            rows = copy.deepcopy(self.rows)
            rows[0].update(change)
            with self.subTest(change=change), self.assertRaises(ValueError):
                b.validate_rows(rows)

    def test_duplicate_or_missing_wave_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            b.validate_rows(self.rows + [self.rows[0]])
        with self.assertRaisesRegex(ValueError, 'five waves'):
            b.validate_rows(self.rows[1:])

    def test_condition_mutation_rejected(self):
        rows = copy.deepcopy(self.rows)
        rows[0]['group_condition'] = 'individual'
        with self.assertRaisesRegex(ValueError, 'condition changes'):
            b.validate_rows(rows)

    def test_unexpected_field_and_empty_samples_rejected(self):
        rows = copy.deepcopy(self.rows)
        rows[0]['genetic_score'] = 1
        with self.assertRaisesRegex(ValueError, 'Unexpected'):
            b.validate_rows(rows)
        for call in (lambda: b.validate_rows([]), lambda: b.fit([]),
                     lambda: b.score([], b.fit(self.train)), lambda: b.split_games([])):
            with self.assertRaises(ValueError):
                call()


if __name__ == '__main__':
    unittest.main()
