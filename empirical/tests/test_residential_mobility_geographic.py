"""All-state observed-source checks plus independent one-hot score enumeration."""
from copy import deepcopy
import csv
from fractions import Fraction as F
import io
import json
from math import fsum
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.residential_mobility.ingest import AGES, GEO_ID, ROOT, serialize
from empirical.residential_mobility.geographic import (
    CATS, GEOGRAPHIES, METHODS, METRICS, PRIOR_ROOT, STATE_ROOT, STATES, TABLE,
    evaluate, extract_panel, fit_state_baselines, load_state_prior, state_excerpt,
)


class GeographicMobilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prior, cls.blobs = load_state_prior()
        cls.result = evaluate()
        cls.target_data = (ROOT / 'raw/acsdt1y2024-b07001.dat').read_bytes()
        cls.target_meta = (ROOT / 'raw/B07001.json').read_bytes()
        # Parse source columns directly, without using the production extractor.
        cls.raw = {}
        for year, data in ((2023, cls.blobs['state_table']), (2024, cls.target_data)):
            cls.raw[year] = {r['GEO_ID']: r for r in csv.DictReader(io.StringIO(data.decode()), delimiter='|')
                             if r['GEO_ID'] in GEOGRAPHIES}

    def test_complete_sources_and_all_96_state_national_identities(self):
        self.assertEqual(len(STATES), 51)
        self.assertEqual(len(set(STATES)), 51)
        for year in (2023, 2024):
            for i in range(1, 97):
                key = f'B07001_E{i:03}'
                self.assertEqual(sum(int(self.raw[year][s][key]) for s in STATES), int(self.raw[year][GEO_ID][key]))
                for g in GEOGRAPHIES:
                    self.assertGreaterEqual(int(self.raw[year][g][f'B07001_M{i:03}']), 0)
            for g in GEOGRAPHIES:
                for i in range(1, 17):
                    self.assertGreater(int(self.raw[year][g][f'B07001_E{i:03}']), 0)
        # DC's retained structural zero is not silently replaced with smoothing.
        self.assertTrue(all(self.prior['0400000US11'][i]['estimate'] == 0 for i in range(48, 64)))

    def test_exact_excerpt_bytes_and_missing_duplicate_rejection(self):
        data = self.blobs['state_table']
        self.assertEqual(state_excerpt(data), data)
        self.assertEqual(len(data.splitlines()), 53)
        lines = data.splitlines(keepends=True)
        for bad in (b'', b''.join(lines[:-1]), data + lines[-1]):
            with self.assertRaisesRegex(ValueError, '51 state'):
                state_excerpt(bad)
        self.assertEqual(state_excerpt(data + b'other|ignored\r\n'), data)
        crlf = b'\r\n'.join(data.splitlines()) + b'\r\n'
        self.assertEqual(state_excerpt(crlf), crlf)

    def test_integrity_manifest_and_original_mismatch_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'prior'
            shutil.copytree(STATE_ROOT, root)
            base = json.loads((root / 'manifest.json').read_text())
            cases = []
            for key, value in (('year', 2024), ('geographies', list(STATES)), ('retrieved_at_utc', 'wrong')):
                m = deepcopy(base); m[key] = value; cases.append(m)
            m = deepcopy(base); m['complete_table_download']['sha256'] = '0'*64; cases.append(m)
            m = deepcopy(base); m['source']['sha256'] = '0'*64; cases.append(m)
            m = deepcopy(base); m['source']['bytes'] = True; cases.append(m)
            for m in cases:
                (root / 'manifest.json').write_bytes(serialize(m))
                with self.assertRaisesRegex(ValueError, 'integrity'):
                    load_state_prior(root)
            (root / 'manifest.json').write_bytes(serialize(base))
            (root / TABLE).write_bytes(self.blobs['state_table'] + b'corrupt')
            with self.assertRaises(ValueError):
                load_state_prior(root)
            with self.assertRaisesRegex(ValueError, 'Original table'):
                load_state_prior(original_table=STATE_ROOT / TABLE)

    def test_malformed_sources_and_national_partition_rejected(self):
        lines = self.blobs['state_table'].decode().splitlines()
        cells = lines[2].split('|')
        # Each of these edits is coherent within a state table but inconsistent
        # with the unchanged national reference, detecting cross-state checking.
        for column in ('B07001_E001', 'B07001_E002', 'B07001_E017', 'B07001_E018'):
            idx = lines[0].split('|').index(column)
            cells[idx] = str(int(cells[idx]) + 1)
        lines[2] = '|'.join(cells)
        with self.assertRaisesRegex(ValueError, 'State-to-national'):
            extract_panel('\n'.join(lines).encode(), self.blobs['metadata'])
        for value in ('', '-666666666', 'NaN', '1.5'):
            lines = self.blobs['state_table'].decode().splitlines()
            cells = lines[2].split('|'); cells[2] = value; lines[2] = '|'.join(cells)
            with self.assertRaises(ValueError):
                extract_panel('\n'.join(lines).encode(), self.blobs['metadata'])

    def test_prior_fit_isolated_and_complete(self):
        before = deepcopy(self.prior)
        with patch('empirical.residential_mobility.geographic.load_verified', side_effect=AssertionError('target access')):
            models = fit_state_baselines(self.prior)
        self.assertEqual(self.prior, before)
        for s in STATES:
            for method in METHODS:
                for a in AGES:
                    self.assertEqual(sum(models[s][method][a].values()), 1)
        with self.assertRaisesRegex(ValueError, 'complete'):
            fit_state_baselines({s: rows for s, rows in self.prior.items() if s != STATES[0]})
        altered = deepcopy(self.prior)
        for i in (0, 1, 16, 17):
            altered[STATES[0]][i]['estimate'] += 1
        with self.assertRaisesRegex(ValueError, 'state-to-national'):
            fit_state_baselines(altered)

    def test_predictions_unchanged_by_replacement_target(self):
        fake = {'acsdt1y2024-b07001.dat': self.blobs['state_table'], 'B07001.json': self.blobs['metadata']}
        with patch('empirical.residential_mobility.geographic.load_verified', return_value=fake):
            alternate = evaluate()
        self.assertEqual(alternate['fitted_2023_probabilities'], self.result['fitted_2023_probabilities'])
        for state in alternate['by_state'].values():
            scores = state['methods']['state_age']['target_age_weighted_scores']
            self.assertEqual(scores['total_variation'], 0)
            self.assertEqual(scores['excess_brier'], 0)

    def test_every_probability_cell_and_one_hot_brier_independently(self):
        fitted = self.result['fitted_2023_probabilities']
        expected_states = {}
        def prob(year, g, age):
            row = self.raw[year][g]
            return [F(int(row[f'B07001_E{k*16+age+1:03}']), int(row[f'B07001_E{age+1:03}'])) for k in range(1, 6)]
        for state in STATES:
            means = {m: {metric: F(0) for metric in METRICS} for m in METHODS}
            for offset, age in enumerate(AGES, 1):
                q = prob(2024, state, offset)
                w = F(int(self.raw[2024][state][f'B07001_E{offset+1:03}']), int(self.raw[2024][state]['B07001_E001']))
                p = dict(state_age=prob(2023, state, offset), national_age=prob(2023, GEO_ID, offset),
                         state_pooled=prob(2023, state, 0), national_pooled=prob(2023, GEO_ID, 0),
                         always_same_house=[F(1), F(0), F(0), F(0), F(0)])
                encoded = dict(state_age=fitted['state_age'][state][age], national_age=fitted['national_age'][age],
                               state_pooled=fitted['state_pooled'][state], national_pooled=fitted['national_pooled'],
                               always_same_house=fitted['always_same_house'])
                for method in METHODS:
                    self.assertEqual([F(encoded[method][c]) for c in CATS], p[method])
                    brier = sum(q[o] * sum((p[method][c] - int(c == o))**2 for c in range(5)) for o in range(5))
                    exact = dict(total_variation=sum(abs(x-y) for x,y in zip(p[method],q))/2,
                                 expected_categorical_brier=brier, excess_brier=sum((x-y)**2 for x,y in zip(p[method],q)))
                    actual = self.result['by_state'][state]['methods'][method]['by_age'][age]
                    for metric in METRICS:
                        self.assertEqual(actual[metric], float(exact[metric]))
                        means[method][metric] += w * exact[metric]
            expected_states[state] = means
            for method in METHODS:
                self.assertEqual(self.result['by_state'][state]['methods'][method]['target_age_weighted_scores'],
                                 {k: float(v) for k,v in means[method].items()})
        for weighting in self.result['score_summaries']:
            for method in METHODS:
                for metric in METRICS:
                    weights = {s: F(1, 51) if weighting == 'equal_state_target_age' else
                               F(int(self.raw[2024][s]['B07001_E001']), int(self.raw[2024][GEO_ID]['B07001_E001'])) for s in STATES}
                    expected = fsum(float(weights[s] * expected_states[s][method][metric]) for s in STATES)
                    self.assertEqual(self.result['score_summaries'][weighting][method][metric], expected)

    def test_unfavorable_states_cells_and_pooled_reversal_retained(self):
        result = self.result
        comparison = result['state_age_vs_national_age']
        for metric in ('total_variation', 'excess_brier'):
            self.assertEqual(comparison['target_age_weighted_states'][metric],
                             dict(state_age_lower=43, national_age_lower=8, equal=0))
            self.assertEqual(sum(comparison['state_age_cells'][metric].values()), 765)
            pooled = result['target_composition_standardized_national']
            self.assertGreater(pooled['state_age']['scores'][metric], pooled['national_age']['scores'][metric])
            self.assertGreater(pooled['national_age']['scores'][metric], pooled['national_pooled']['scores'][metric])
        self.assertEqual(comparison['state_age_cells']['total_variation']['state_age_lower'], 513)
        self.assertEqual(comparison['state_age_cells']['excess_brier']['state_age_lower'], 503)
        self.assertEqual(result['score_summaries']['target_state_and_age']['state_age']['total_variation'], 0.01064814842506516)
        self.assertEqual(result['score_summaries']['target_state_and_age']['national_age']['total_variation'], 0.021171338703043177)

    def test_scope_and_retained_report_reproduction(self):
        for flag in ('held_out_validation_established', 'prospective_issuance_established',
                     'causal_policy_effect_identified', 'institutional_ranking_established', 'integrated_society_calibrated'):
            self.assertIs(self.result[flag], False)
        self.assertEqual(set(self.result['by_state']), set(STATES))
        report = ROOT.parents[1] / 'validation/residential_mobility_geographic/retrospective.json'
        self.assertEqual(report.read_bytes(), serialize(self.result))

    def test_cli_reproduction_and_write_guards(self):
        command = [sys.executable, '-m', 'empirical.residential_mobility.geographic', '--output']
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'result.json'
            run = subprocess.run(command + [str(p)], capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertEqual(p.read_bytes(), serialize(self.result))
            run = subprocess.run(command + [str(p)], capture_output=True, text=True)
            self.assertNotEqual(run.returncode, 0)
            self.assertIn('overwrite', run.stderr)
            link = Path(directory) / 'link.json'; link.symlink_to(Path(directory) / 'missing')
            for target, message in ((link, 'symlink'), (ROOT / 'forbidden.json', 'outside empirical'),
                                    (ROOT.parents[1] / 'history/forbidden.json', 'outside empirical')):
                run = subprocess.run(command + [str(target)], capture_output=True, text=True)
                self.assertNotEqual(run.returncode, 0)
                self.assertIn(message, run.stderr)


if __name__ == '__main__':
    unittest.main()
