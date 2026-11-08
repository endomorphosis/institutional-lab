"""Synthetic replicate arithmetic and boundary tests, not empirical validation."""
from copy import deepcopy
import hashlib
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.residential_mobility.ensemble import DESIGN, DIGESTS, evaluate_ensemble
from empirical.residential_mobility.evaluate import CATS, CONTRACT, evaluate
from empirical.residential_mobility.ingest import AGES, serialize


def fixture():
    # No reference counts used to generate these synthetic observations.
    runs = []
    for seed, category, n in ((1, CATS[0], 1), (2, CATS[1], 100)):
        runs.append(dict(seed=seed, observation=dict(
            observation_contract=deepcopy(CONTRACT), benchmark_use='unknown',
            counts={age: {c: n if c == category else 0 for c in CATS} for age in AGES})))
    return dict(manifest={**{key: hashlib.sha256(key.encode()).hexdigest() for key in DIGESTS},
                          'replicate_design': DESIGN}, replicates=runs)


class EnsembleTests(unittest.TestCase):
    def test_equal_run_not_population_weight_and_analytic_variance(self):
        out = evaluate_ensemble(fixture())
        for row in [out['pooled_simulated_shares'], *[r['simulated_shares'] for r in out['by_age']]]:
            for category in CATS[:2]:
                self.assertEqual(row[category]['mean'], .5)
                self.assertAlmostEqual(row[category]['sample_sd'], math.sqrt(.5))
                self.assertAlmostEqual(row[category]['conditional_monte_carlo_se'], .5)
                self.assertEqual(row[category]['minimum'], 0)
                self.assertEqual(row[category]['maximum'], 1)
            self.assertEqual(row[CATS[2]]['sample_sd'], 0)
        self.assertEqual([r['person_observation_count'] for r in out['runs']], [15, 1500])

    def test_discrepancy_is_mean_of_run_metrics(self):
        data = fixture()
        out = evaluate_ensemble(data)
        individual = [evaluate(r['observation']) for r in data['replicates']]
        for key in out['metrics']:
            a, b = [r[key] for r in individual]
            self.assertAlmostEqual(out['metrics'][key]['mean'], (a+b)/2)
            self.assertAlmostEqual(out['metrics'][key]['sample_sd'], abs(a-b)/math.sqrt(2))
        for i, row in enumerate(out['by_age']):
            self.assertEqual(row['age'], AGES[i])
            self.assertAlmostEqual(row['total_variation']['mean'],
                                   sum(r['by_age'][i]['total_variation'] for r in individual)/2)

    def test_immutable_inputs_and_reference_provenance(self):
        data = fixture()
        before = deepcopy(data)
        out = evaluate_ensemble(data)
        self.assertEqual(data, before)
        self.assertEqual(out['input_sha256'], hashlib.sha256(serialize(data)).hexdigest())
        for r, run in zip(out['runs'], data['replicates']):
            single = evaluate(run['observation'])
            self.assertEqual(r['input_sha256'], single['input_sha256'])
            self.assertEqual(out['source_sha256'], single['source_sha256'])
        out['manifest'][DIGESTS[0]] = 'changed'
        self.assertEqual(data, before)

    def test_identical_outputs_not_validation_or_independence(self):
        data = fixture()
        data['replicates'][1]['observation'] = deepcopy(data['replicates'][0]['observation'])
        out = evaluate_ensemble(data)
        self.assertEqual(out['metrics']['pooled_total_variation']['sample_sd'], 0)
        self.assertFalse(out['scientific_validity_established'])
        self.assertFalse(out['held_out_validation_established'])
        self.assertIn('not_established', out['independence_status'])

    def test_reject_invalid_seeds(self):
        for seed in (True, -1, 1, 2.0, '2', None):
            data = fixture()
            data['replicates'][1]['seed'] = seed
            with self.subTest(seed=seed), self.assertRaises(ValueError):
                evaluate_ensemble(data)

    def test_reject_malformed_manifests(self):
        for value in ('a'*63, 'A'*64, 'g'*64, 5, None):
            data = fixture()
            data['manifest'][DIGESTS[0]] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                evaluate_ensemble(data)
        for value in ({}, None, {'person_ids': []}):
            data = fixture()
            data['manifest'] = value
            with self.assertRaises(ValueError):
                evaluate_ensemble(data)
        data = fixture()
        data['manifest']['replicate_design'] = 'unknown'
        with self.assertRaises(ValueError):
            evaluate_ensemble(data)

    def test_reject_extra_fields_and_invalid_run_lists(self):
        for location in ('top', 'run', 'observation', 'manifest'):
            data = fixture()
            target = {'top': data, 'run': data['replicates'][0],
                      'observation': data['replicates'][0]['observation'],
                      'manifest': data['manifest']}[location]
            target['person_ids'] = ['private']
            with self.subTest(location=location), self.assertRaises(ValueError):
                evaluate_ensemble(data)
        for runs in ([], [fixture()['replicates'][0]], None, {}, [None, None]):
            data = fixture()
            data['replicates'] = runs
            with self.assertRaises(ValueError):
                evaluate_ensemble(data)

    def test_reject_mixed_tuning_roles(self):
        data = fixture()
        data['replicates'][1]['observation']['benchmark_use'] = 'used_for_tuning'
        with self.assertRaisesRegex(ValueError, 'benchmark_use'):
            evaluate_ensemble(data)

    def test_existing_contract_and_counts_gates_preserved(self):
        for change in ('coverage', 'counts'):
            data = fixture()
            obs = data['replicates'][0]['observation']
            if change == 'coverage':
                obs['observation_contract']['coverage'] = 'households_only'
            else:
                obs['counts'][AGES[0]][CATS[0]] = True
            with self.assertRaises(ValueError):
                evaluate_ensemble(data)

    def test_reject_reference_changed_between_runs(self):
        data = fixture()
        outputs = [evaluate(r['observation']) for r in data['replicates']]
        outputs[1]['source_sha256']['B07001.json'] = '0'*64
        with patch('empirical.residential_mobility.ensemble.evaluate', side_effect=outputs):
            with self.assertRaisesRegex(ValueError, 'Reference evidence changed'):
                evaluate_ensemble(data)

    def test_three_replicates_and_order_invariance(self):
        data = fixture()
        third = deepcopy(data['replicates'][0])
        third['seed'] = 3
        data['replicates'].append(third)
        out = evaluate_ensemble(data)
        self.assertEqual(out['replicate_count'], 3)
        self.assertAlmostEqual(out['pooled_simulated_shares'][CATS[0]]['mean'], 2/3)
        self.assertAlmostEqual(out['pooled_simulated_shares'][CATS[0]]['sample_sd'], math.sqrt(1/3))
        data['replicates'].reverse()
        reverse = evaluate_ensemble(data)
        self.assertEqual(out['metrics'], reverse['metrics'])
        self.assertEqual(out['by_age'], reverse['by_age'])

    def test_cli_success_and_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory)/'runs.json'
            path.write_bytes(serialize(fixture()))
            cmd = [sys.executable, '-m', 'empirical.residential_mobility.ensemble', str(path)]
            ok = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            self.assertIn('replicate_count', ok.stdout)
            path.write_text('{}')
            bad = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0)
            self.assertIn('Mobility ensemble rejected:', bad.stderr)
            self.assertEqual(bad.stdout, '')


if __name__ == '__main__':
    unittest.main()
