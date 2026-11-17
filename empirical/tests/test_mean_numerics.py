"""Synthetic numerical edge cases, never observed historical evidence."""
import hashlib
import json
import math
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from empirical.analyze import FIELDS, NUMERIC, ingest, summarize


class MeanNumericsTests(unittest.TestCase):
    def report(self, values):
        rows = [dict(country='Synthetic', year=i+1, institution='Test',
                     **{k: (v if k == 'gdp_per_capita' else None) for k in NUMERIC})
                for i, v in enumerate(values)]
        manifest = dict(data_kind='synthetic_test_fixture', source_url='https://example.invalid',
                        dataset_version='test-only', sha256='test-only')
        return summarize(rows, manifest)

    def metric(self, values):
        return self.report(values)['groups_sorted_alphabetically_not_ranked']['Test']['metrics']['gdp_per_capita']

    def test_finite_inputs_do_not_overflow(self):
        for values in ([1e308, 1e308], [sys.float_info.max]*3,
                       [sys.float_info.max, 0., sys.float_info.max]):
            with self.subTest(values=values):
                expected = float(sum(map(Fraction, values))/len(values))
                self.assertEqual(self.metric(values)['mean'], expected)
                json.dumps(self.report(values), allow_nan=False)

    def test_subnormals_and_zero(self):
        tiny = math.ulp(0.)
        for values in ([tiny, tiny], [tiny, 0.], [tiny, tiny, 0.], [0., 0.]):
            self.assertEqual(self.metric(values)['mean'],
                             float(sum(map(Fraction, values))/len(values)))

    def test_missingness_unchanged(self):
        self.assertEqual(self.metric([None, 1e308, None, 1e308]),
                         dict(n_observed=2, n_missing=2, mean=1e308))
        self.assertEqual(self.metric([None, None]),
                         dict(n_observed=0, n_missing=2, mean=None))

    def test_random_scale_exact_oracle_and_order(self):
        rng = random.Random(1701)
        for _ in range(100):
            values = [math.ldexp(rng.random(), rng.randint(-1073, 1023)) for _ in range(20)]
            expected = float(sum(map(Fraction, values))/len(values))
            self.assertEqual(self.metric(values)['mean'], expected)
            self.assertEqual(self.metric(values[::-1])['mean'], expected)

    def test_ingestion_and_cli_extreme_valid_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            csv = root/'synthetic.csv'
            csv.write_text(','.join(FIELDS)+'\nSynthetic,2000,A,0.5,1e308,70,0\n'
                           'Synthetic,2001,A,0.5,1e308,70,1\n')
            manifest = root/'provenance.json'
            manifest.write_text(json.dumps(dict(
                data_kind='synthetic_test_fixture', source_url='https://example.invalid',
                dataset_version='test-only', sha256=hashlib.sha256(csv.read_bytes()).hexdigest(),
                variable_mapping={k:'synthetic fixture '+k for k in FIELDS})))
            rows, metadata = ingest(csv, manifest)
            expected = summarize(rows, metadata)
            script = Path(__file__).resolve().parents[1]/'analyze.py'
            result = subprocess.run([sys.executable, str(script), str(csv), str(manifest)],
                                    text=True, capture_output=True, check=True)
            self.assertEqual(json.loads(result.stdout), expected)
            self.assertEqual(expected['groups_sorted_alphabetically_not_ranked']['A']
                             ['metrics']['gdp_per_capita']['mean'], 1e308)
