"""Observed-source reproduction and separately constructed score/guard checks."""
from copy import deepcopy
from fractions import Fraction as F
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.residential_mobility.ingest import AGES, CATEGORIES, ROOT, extract, load_verified, serialize
from empirical.residential_mobility.temporal import (
    CATS, METHODS, PRIOR_ROOT, TABLE, _counts, _score, evaluate, fit_baselines,
    load_prior, national_excerpt,
)


class TemporalMobilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows, cls.blobs = load_prior()
        cls.result = evaluate()

    def test_observed_source_totals_moes_and_complete_partitions(self):
        self.assertEqual(len(self.rows), 96)
        self.assertEqual([self.rows[g * 16]['estimate'] for g in range(6)],
            [331383809, 291381909, 19949058, 10077853, 7550415, 2424574])
        self.assertTrue(all(type(r['moe_90']) is int and r['moe_90'] >= 0 for r in self.rows))
        for c in CATEGORIES:
            self.assertEqual(sum(r['estimate'] for r in self.rows if r['category'] == c and r['age'] in AGES),
                             next(r['estimate'] for r in self.rows if r['category'] == c and r['age'] == '1 year and over'))
        for a in AGES:
            self.assertEqual(sum(r['estimate'] for r in self.rows if r['age'] == a and r['category'] in CATS),
                             next(r['estimate'] for r in self.rows if r['age'] == a and r['category'] == 'total'))

    def test_byte_exact_excerpt_and_original_verification(self):
        retained = self.blobs[TABLE]
        self.assertEqual(national_excerpt(retained), retained)
        data = b'GEO_ID|x\r\nother|5\r\n0100000US|7\r\nlast|8\r\n'
        self.assertEqual(national_excerpt(data), b'GEO_ID|x\r\n0100000US|7\r\n')
        for bad in (b'', b'header\n', data + b'0100000US|9\r\n'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                national_excerpt(bad)
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'not-original.dat'
            p.write_bytes(retained)
            with self.assertRaisesRegex(ValueError, 'Original table'):
                load_prior(original_table=p)

    def test_source_integrity_and_year_urls_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            p = Path(directory) / 'prior'
            shutil.copytree(PRIOR_ROOT, p)
            base = json.loads((p / 'manifest.json').read_text())
            cases = []
            m = deepcopy(base); m['year'] = 2024; cases.append(m)
            m = deepcopy(base); m['geography'] = '0400000US01'; cases.append(m)
            m = deepcopy(base); m['sources'][TABLE]['url'] = m['sources'][TABLE]['url'].replace('2023', '2024'); cases.append(m)
            m = deepcopy(base); m['sources'][TABLE]['sha256'] = '0' * 64; cases.append(m)
            for m in cases:
                (p / 'manifest.json').write_bytes(serialize(m))
                with self.assertRaises(ValueError):
                    load_prior(p)
            (p / 'manifest.json').write_bytes(serialize(base))
            (p / 'raw' / TABLE).write_bytes(self.blobs[TABLE] + b'corrupt')
            with self.assertRaisesRegex(ValueError, 'integrity'):
                load_prior(p)

    def test_fit_is_prior_only_and_input_unchanged(self):
        before = deepcopy(self.rows)
        with patch('empirical.residential_mobility.temporal.load_verified', side_effect=AssertionError('target access')):
            fitted = fit_baselines(self.rows)
        self.assertEqual(self.rows, before)
        self.assertEqual(set(fitted), set(METHODS))
        for a in AGES:
            n = next(r['estimate'] for r in self.rows if r['age'] == a and r['category'] == 'total')
            for c in CATS:
                value = next(r['estimate'] for r in self.rows if r['age'] == a and r['category'] == c)
                self.assertEqual(fitted['prior_age_profile'][a][c], F(value, n))
            for method in METHODS:
                self.assertEqual(sum(fitted[method][a].values()), 1)
        self.assertEqual(len({tuple(r.values()) for r in fitted['prior_pooled'].values()}), 1)
        fitted['prior_pooled'][AGES[0]]['same_house'] = F(0)
        self.assertNotEqual(fitted['prior_pooled'][AGES[1]]['same_house'], 0)

    def test_model_probabilities_do_not_change_with_target_evidence(self):
        # A coherent alternate target equals the prior-year counts. It is a
        # synthetic isolation test, never a claimed alternative observed source.
        fake = {'acsdt1y2024-b07001.dat': self.blobs[TABLE], 'B07001.json': self.blobs['B07001.json']}
        with patch('empirical.residential_mobility.temporal.load_verified', return_value=fake):
            alternate = evaluate()
        for method in METHODS:
            for age in AGES:
                self.assertEqual(self.result['methods'][method]['by_age'][age]['probabilities'],
                                 alternate['methods'][method]['by_age'][age]['probabilities'])
        for scores in alternate['methods']['prior_age_profile']['age_weighted_scores'].values():
            self.assertEqual(F(scores['total_variation']), 0)
            self.assertEqual(F(scores['excess_brier']), 0)

    def test_invalid_training_tables(self):
        variants = [self.rows[:-1], self.rows + [self.rows[0]]]
        for value in (-1, True, 1.5):
            rows = deepcopy(self.rows); rows[0]['estimate'] = value; variants.append(rows)
        rows = deepcopy(self.rows); rows[1]['estimate'] += 1; variants.append(rows)
        rows = deepcopy(self.rows); rows[1]['age'] = 'unsupported'; variants.append(rows)
        rows = deepcopy(self.rows)
        for row in rows:
            row['estimate'] = 0
        variants.append(rows)
        for rows in variants:
            with self.subTest(rows=rows[:1]), self.assertRaises(ValueError):
                fit_baselines(rows)

    def test_brier_against_explicit_one_hot_outcomes(self):
        p = dict(zip(CATS, map(F, ('1/2', '1/4', '1/8', '1/8', '0'))))
        q = dict(zip(CATS, map(F, ('1/5', '1/5', '1/5', '1/5', '1/5'))))
        score = _score(p, q)
        brute = sum(q[outcome] * sum((p[c] - int(c == outcome)) ** 2 for c in CATS) for outcome in CATS)
        self.assertEqual(score['expected_categorical_brier'], brute)
        self.assertEqual(brute, score['observed_distribution_term'] + score['excess_brier'])
        self.assertEqual(score['total_variation'], F(7, 20))
        self.assertEqual(_score(p, p)['excess_brier'], 0)
        for c in CATS:
            point = {k: int(k == c) for k in CATS}
            s = _score(point, q)
            self.assertIsInstance(s['total_variation'], F)
            self.assertEqual(s['expected_categorical_brier'], 2 * (1 - q[c]))
        for bad in ({}, {**p, 'other': F(0)}, {**p, 'same_house': True}, {**p, 'same_house': -1}, {**p, 'same_house': 0.5}):
            with self.assertRaises(ValueError):
                _score(bad, q)

    def test_weights_and_independent_score_reconciliation(self):
        r = self.result
        target = load_verified(ROOT)
        rows = extract(target['acsdt1y2024-b07001.dat'], target['B07001.json'])
        counts = _counts(rows)
        weights = r['evaluation_age_weights']
        for w in weights.values():
            self.assertEqual(sum(map(F, w.values())), 1)
        for method in METHODS:
            model = r['methods'][method]
            for weight, values in weights.items():
                independent_brier = F(0)
                for age in AGES:
                    p = {c: F(model['by_age'][age]['probabilities'][c]) for c in CATS}
                    n = sum(counts[age].values())
                    independent_brier += F(values[age]) * sum(F(counts[age][o], n) * sum((p[c] - int(c == o)) ** 2 for c in CATS) for o in CATS)
                self.assertEqual(independent_brier, F(model['age_weighted_scores'][weight]['expected_categorical_brier']))
            pooled = {c: F(v) for c, v in model['target_age_standardized_pooled_probabilities'].items()}
            self.assertEqual(sum(pooled.values()), 1)
            self.assertLessEqual(F(model['target_age_standardized_pooled_scores']['total_variation']),
                                 F(model['age_weighted_scores']['target_2024_age']['total_variation']))

    def test_observed_all_age_improvement_and_pooled_reversal(self):
        models = self.result['methods']
        for a in AGES:
            for metric in ('total_variation', 'excess_brier'):
                self.assertLess(F(models['prior_age_profile']['by_age'][a]['scores'][metric]),
                                F(models['prior_pooled']['by_age'][a]['scores'][metric]))
        for metric in ('total_variation', 'excess_brier'):
            self.assertGreater(F(models['prior_age_profile']['target_age_standardized_pooled_scores'][metric]),
                               F(models['prior_pooled']['target_age_standardized_pooled_scores'][metric]))
        self.assertAlmostEqual(float(F(models['prior_age_profile']['age_weighted_scores']['target_2024_age']['total_variation'])), .0038950457071339774)
        self.assertAlmostEqual(float(F(models['prior_pooled']['age_weighted_scores']['target_2024_age']['total_variation'])), .054998773887111226)

    def test_retained_report_reproduction_and_scope(self):
        report = ROOT.parents[1] / 'validation' / 'residential_mobility_temporal' / 'retrospective.json'
        self.assertEqual(report.read_bytes(), serialize(self.result))
        for key in ('held_out_validation_established', 'prospective_issuance_established',
                    'integrated_society_calibrated', 'causal_policy_effect_identified'):
            self.assertIs(self.result[key], False)
        self.assertEqual(self.result['source_observations']['2023'], self.rows)
        self.assertEqual(len(self.result['source_observations']['2024']), 96)

    def test_cli_readonly_reproducibility_and_guarded_outputs(self):
        command = [sys.executable, '-m', 'empirical.residential_mobility.temporal', '--output']
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / 'result.json'
            result = subprocess.run(command + [str(target)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(target.read_bytes(), serialize(self.result))
            result = subprocess.run(command + [str(target)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('overwrite', result.stderr)
            link = Path(directory) / 'link.json'; link.symlink_to(Path(directory) / 'missing')
            result = subprocess.run(command + [str(link)], capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn('symlink', result.stderr)
            for p in (ROOT / 'forbidden.json', ROOT.parents[1] / 'history' / 'forbidden.json'):
                result = subprocess.run(command + [str(p)], capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('outside empirical', result.stderr)
                self.assertFalse(p.exists())


if __name__ == '__main__':
    unittest.main()
