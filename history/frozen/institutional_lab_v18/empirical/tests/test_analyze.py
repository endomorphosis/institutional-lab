"""Fixtures here are artificial and never represent historical observations."""
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

MODULE = Path(__file__).resolve().parents[1] / 'analyze.py'
spec = importlib.util.spec_from_file_location('empirical_analyze', MODULE)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class BoundaryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.csv = Path(self.tmp.name) / 'SYNTHETIC_TEST_ONLY.csv'
        self.manifest = Path(self.tmp.name) / 'manifest.json'

    def write(self, body, **overrides):
        self.csv.write_text(','.join(m.FIELDS) + '\n' + body)
        manifest = {'source_url': 'https://example.invalid/synthetic-test-only',
                    'dataset_version': 'synthetic-v1', 'data_kind': 'synthetic_test_fixture',
                    'sha256': hashlib.sha256(self.csv.read_bytes()).hexdigest(),
                    'variable_mapping': {k: 'synthetic fixture field: ' + k for k in m.FIELDS}}
        manifest.update(overrides)
        self.manifest.write_text(json.dumps(manifest))
        return m.ingest(self.csv, self.manifest)

    def test_missingness_retained_and_synthetic_label(self):
        rows, manifest = self.write('Testland,2000,A,0.5,100,70,0\nTestland,2001,A,,,71,1\n')
        report = m.summarize(rows, manifest)
        metric = report['groups_sorted_alphabetically_not_ranked']['A']['metrics']['gdp_per_capita']
        self.assertEqual(metric, {'mean': 100, 'n_missing': 1, 'n_observed': 1})
        self.assertIn('NOT HISTORICAL', report['synthetic_data_warning'])
        self.assertIn('not causal', report['warning'])

    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            self.write('Testland,2000,A,0.5,100,70,0\nTestland,2000,B,0.5,100,70,1\n')

    def test_bad_hash_rejected(self):
        with self.assertRaisesRegex(ValueError, 'SHA-256'):
            self.write('Testland,2000,A,0.5,100,70,0\n', sha256='0' * 64)

    def test_numeric_invalid(self):
        for field, value in [('executive_constraints', '1.1'), ('gdp_per_capita', '-1'),
                             ('life_expectancy', 'nan'), ('leader_transition', '2')]:
            row = dict(zip(m.FIELDS, ['Testland','2000','A','0.5','100','70','0']))
            row[field] = value
            with self.subTest(field=field), self.assertRaises(ValueError):
                self.write(','.join(row[k] for k in m.FIELDS) + '\n')

    def test_missing_identifier_rejected(self):
        with self.assertRaisesRegex(ValueError, 'required'):
            self.write(',2000,A,0.5,100,70,0\n')

    def test_mapping_required(self):
        with self.assertRaisesRegex(ValueError, 'variable_mapping'):
            self.write('Testland,2000,A,0.5,100,70,0\n', variable_mapping={'country': 'fake'})

    def test_empty_rejected(self):
        with self.assertRaisesRegex(ValueError, 'no observations'):
            self.write('')

    def test_invalid_manifest_types(self):
        with self.assertRaisesRegex(ValueError, 'strings'):
            self.write('Testland,2000,A,0.5,100,70,0\n', source_url=123)
        self.manifest.write_text('[]')
        with self.assertRaisesRegex(ValueError, 'JSON object'):
            m.ingest(self.csv, self.manifest)

    def test_schema_rejected(self):
        self.write('Testland,2000,A,0.5,100,70,0\n')
        self.csv.write_text('country,year\nTestland,2000\n')
        manifest = json.loads(self.manifest.read_text())
        manifest['sha256'] = hashlib.sha256(self.csv.read_bytes()).hexdigest()
        self.manifest.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(ValueError, 'schema'):
            m.ingest(self.csv, self.manifest)


if __name__ == '__main__':
    unittest.main()
