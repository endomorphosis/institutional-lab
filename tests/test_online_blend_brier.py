import copy
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.v22.evaluate import ROOT
from empirical.v24.online_blend_brier import COMPONENTS, METHODS, WEIGHTINGS, evaluate
from empirical.v24.online_transition_blend import evaluate as blend_evaluate
from empirical.v24.realized_core_brier import evaluate as core_evaluate
from institutional_lab.empirical_exit_game import _hash


class OnlineBlendBrierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = ROOT / 'sources/monthly.csv'
        with cls.source.open(newline='') as stream:
            reader = csv.DictReader(stream)
            cls.fields = reader.fieldnames
            cls.rows = list(reader)
        cls.result = evaluate(cls.source)
        cls.core = core_evaluate(cls.source)
        cls.blend = blend_evaluate(cls.source)

    def test_raw_csv_frozen_predictions_and_one_hot_oracle(self):
        """Rebuild online selection without using its fitter or score helper."""
        rows = self.rows
        month_index = {row['month']:i for i, row in enumerate(rows)}
        contributions = []
        previous_pairs = []

        def fit(training):
            return [[sum(F(row[a+b]) for row in training) /
                     sum(F(row[a+c]) for row in training for c in 'EUN')
                     for b in 'EUN'] for a in 'EUN']

        for record in self.result['endpoints']:
            i = month_index[record['origin_month']]
            target = rows[i+1]
            self.assertEqual(record['target_month'], target['month'])
            pooled = fit(rows[1:i+1])
            lagged = fit([rows[i]])
            numerator = sum((term[0] for term in contributions[-6:]), F(0))
            denominator = sum((term[1] for term in contributions[-6:]), F(0))
            # Independent exact enumeration also checks zero-curvature/tie rules.
            alpha = min((F(k, 1000) for k in range(1001)),
                        key=lambda a: denominator*a*a - 2*numerator*a)
            matrix = [[p+alpha*(l-p) for p, l in zip(pr, lr)]
                      for pr, lr in zip(pooled, lagged)]
            prediction = record['online_blend_prediction']
            self.assertEqual(F(prediction['lagged_weight']), alpha)
            self.assertEqual(F(prediction['training_numerator']), numerator)
            self.assertEqual(F(prediction['training_denominator']), denominator)
            self.assertEqual(prediction['training_pairs'], previous_pairs[-6:])
            self.assertEqual(prediction['training_pair_count'], len(previous_pairs[-6:]))
            self.assertEqual([[F(v) for v in row] for row in prediction['transition_matrix']], matrix)
            matrices = dict(expanding_pooled=pooled, lagged=lagged,
                            persistence=[[F(a == b) for b in range(3)] for a in range(3)],
                            online_blend=matrix)
            masses = [[F(target[a+b]) for b in 'EUN'] for a in 'EUN']
            row_masses = [sum(row) for row in masses]
            total_mass = sum(row_masses)
            actual = [[v/row_masses[i] for v in row] for i, row in enumerate(masses)]
            origin_weights = [F(rows[i][s])/sum(F(rows[i][t]) for t in 'EUN') for s in 'EUN']
            core_weights = [v/total_mass for v in row_masses]
            self.assertEqual(list(map(F, record['origin_stock_weights'])), origin_weights)
            self.assertEqual(list(map(F, record['realized_core_origin_weights'])), core_weights)
            self.assertEqual(F(record['realized_core_mass_thousands']), total_mass)
            for name, predicted in matrices.items():
                scores = []
                for a, state in enumerate('EUN'):
                    expected = sum(actual[a][k] * sum((predicted[a][j]-int(j == k))**2
                                   for j in range(3)) for k in range(3))
                    observed = 1-sum(v*v for v in actual[a])
                    oracle = dict(expected_brier=expected, observed_distribution_term=observed,
                                  excess_brier=expected-observed)
                    self.assertEqual({k:F(v) for k, v in record['models'][name]['by_state'][state].items()}, oracle)
                    scores.append(oracle)
                for weighting, weights in zip(WEIGHTINGS, ((F(1, 3),)*3, origin_weights, core_weights)):
                    for component in COMPONENTS:
                        self.assertEqual(F(record['models'][name][weighting][component]),
                                         sum(weights[a]*scores[a][component] for a in range(3)))
                raw_cell_loss = sum(masses[a][k] * sum((predicted[a][j]-int(j == k))**2
                                    for j in range(3)) for a in range(3) for k in range(3))
                self.assertEqual(F(record['models'][name]['realized_core_origin_weighted_mean']['expected_brier']),
                                 raw_cell_loss/total_mass)
            contributions.append((sum((lagged[a][b]-pooled[a][b])*(actual[a][b]-pooled[a][b])
                                      for a in range(3) for b in range(3))/3,
                                  sum((lagged[a][b]-pooled[a][b])**2
                                      for a in range(3) for b in range(3))/3))
            previous_pairs.append(dict(origin_month=record['origin_month'], target_month=record['target_month']))

    def test_summaries_and_paired_estimands(self):
        result = self.result
        records = result['endpoints']
        self.assertEqual(result['endpoint_count'], 24)
        self.assertEqual(result['methods'], list(METHODS))
        total = sum(F(record['realized_core_mass_thousands']) for record in records)
        self.assertEqual(F(result['pooled_realized_core_mass_thousands']), total)
        for weighting in WEIGHTINGS:
            for method in METHODS:
                summary = result['summary'][weighting][method]
                for component in COMPONENTS:
                    self.assertEqual(F(summary[component]),
                                     sum(F(r['models'][method][weighting][component]) for r in records)/24)
                self.assertEqual(F(summary['expected_brier']),
                                 F(summary['observed_distribution_term'])+F(summary['excess_brier']))
            for method in METHODS[:-1]:
                deltas = [F(r['models']['online_blend'][weighting]['excess_brier'])-
                          F(r['models'][method][weighting]['excess_brier']) for r in records]
                comparison = result['online_blend_vs_baselines'][weighting][method]
                self.assertEqual(F(comparison['mean_excess_brier_difference']), sum(deltas)/24)
                self.assertEqual([comparison[k] for k in ('wins', 'ties', 'losses')],
                                 [sum(d < 0 for d in deltas), sum(d == 0 for d in deltas), sum(d > 0 for d in deltas)])
                for record, delta in zip(records, deltas):
                    self.assertEqual(delta, F(record['models']['online_blend'][weighting]['expected_brier'])-
                                     F(record['models'][method][weighting]['expected_brier']))
        for method in METHODS:
            pooled = result['pooled_realized_core_weighted_summary'][method]
            for component in COMPONENTS:
                expected = sum(F(r['realized_core_mass_thousands']) *
                               F(r['models'][method]['realized_core_origin_weighted_mean'][component])
                               for r in records)/total
                self.assertEqual(F(pooled[component]), expected)
            if method != 'online_blend':
                self.assertEqual(F(result['pooled_online_blend_minus_baseline_excess_brier'][method]),
                                 F(result['pooled_realized_core_weighted_summary']['online_blend']['excess_brier'])-
                                 F(pooled['excess_brier']))
        self.assertNotEqual(result['summary']['realized_core_origin_weighted_mean']['online_blend'],
                            result['pooled_realized_core_weighted_summary']['online_blend'])

    def test_upstream_parity_and_no_mutation(self):
        core = copy.deepcopy(self.core)
        blend = copy.deepcopy(self.blend)
        with patch('empirical.v24.online_blend_brier.core_evaluate', return_value=core), \
             patch('empirical.v24.online_blend_brier.blend_evaluate', return_value=blend):
            result = evaluate(self.source)
        self.assertEqual(core, self.core)
        self.assertEqual(blend, self.blend)
        self.assertEqual(result['realized_core_report_hash'], _hash(core))
        self.assertEqual(result['online_blend_report_hash'], _hash(blend))
        for updated, original, prediction in zip(result['endpoints'], core['endpoints'], blend['endpoints']):
            for field in original:
                if field == 'models':
                    for method in METHODS[:-1]:
                        self.assertEqual(updated[field][method], original[field][method])
                else:
                    self.assertEqual(updated[field], original[field])
            for field, value in updated['online_blend_prediction'].items():
                self.assertEqual(value, prediction[field])
            self.assertEqual(updated['models']['online_blend']['equal_row_mean']['excess_brier'],
                             prediction['equal_row_excess_brier']['online_blend'])
        for weighting in WEIGHTINGS:
            for method in METHODS[:-1]:
                self.assertEqual(result['summary'][weighting][method], core['summary'][weighting][method])
        for method in METHODS[:-1]:
            self.assertEqual(result['pooled_realized_core_weighted_summary'][method],
                             core['pooled_realized_core_weighted_summary'][method])

    def test_endpoint_and_provenance_guards(self):
        variants = []
        for mode in ('empty', 'missing', 'duplicate', 'different_target', 'same_origin_other_target', 'provenance', 'score'):
            changed = copy.deepcopy(self.blend)
            if mode == 'empty':
                changed['endpoints'] = []
            elif mode == 'missing':
                changed['endpoints'].pop()
            elif mode == 'duplicate':
                changed['endpoints'].append(copy.deepcopy(changed['endpoints'][0]))
            elif mode == 'different_target':
                changed['endpoints'][0]['target_month'] = '2023-02'
            elif mode == 'same_origin_other_target':
                extra = copy.deepcopy(changed['endpoints'][0])
                extra['target_month'] = '2023-02'
                changed['endpoints'].append(extra)
            elif mode == 'provenance':
                changed['rolling_report_hash'] = 'mismatched'
            else:
                changed['endpoints'][0]['equal_row_excess_brier']['online_blend'] = '1'
            variants.append((mode, changed))
        for mode, changed in variants:
            with self.subTest(mode=mode), \
                 patch('empirical.v24.online_blend_brier.core_evaluate', return_value=self.core), \
                 patch('empirical.v24.online_blend_brier.blend_evaluate', return_value=changed):
                with self.assertRaises(ValueError):
                    evaluate(self.source)
        reordered = copy.deepcopy(self.blend)
        reordered['endpoints'].reverse()
        with patch('empirical.v24.online_blend_brier.core_evaluate', return_value=self.core), \
             patch('empirical.v24.online_blend_brier.blend_evaluate', return_value=reordered):
            self.assertEqual(evaluate(self.source)['endpoints'], self.result['endpoints'])

    def test_target_weights_never_change_origin_predictions(self):
        idx = 10
        record = self.result['endpoints'][idx]
        rows = copy.deepcopy(self.rows)
        target = next(row for row in rows if row['month'] == record['target_month'])
        for state in 'EUN':
            target['U'+state] = str(2*int(target['U'+state]))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'monthly.csv'
            with path.open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=self.fields)
                writer.writeheader()
                writer.writerows(rows)
            after = evaluate(path)
        for before, changed in zip(self.result['endpoints'][:idx+1], after['endpoints'][:idx+1]):
            self.assertEqual(before['online_blend_prediction'], changed['online_blend_prediction'])
        changed = after['endpoints'][idx]
        self.assertEqual(record['observed_transition_rows'], changed['observed_transition_rows'])
        self.assertEqual(record['origin_stock_weights'], changed['origin_stock_weights'])
        self.assertNotEqual(record['realized_core_origin_weights'], changed['realized_core_origin_weights'])
        for method in METHODS:
            self.assertEqual(record['models'][method]['by_state'], changed['models'][method]['by_state'])
            self.assertEqual(record['models'][method]['origin_stock_weighted_mean'],
                             changed['models'][method]['origin_stock_weighted_mean'])
            self.assertNotEqual(record['models'][method]['realized_core_origin_weighted_mean']['expected_brier'],
                                changed['models'][method]['realized_core_origin_weighted_mean']['expected_brier'])

    def test_zero_core_mass_guard(self):
        core = copy.deepcopy(self.core)
        core['endpoints'][0]['realized_core_mass_thousands'] = '0'
        with patch('empirical.v24.online_blend_brier.core_evaluate', return_value=core), \
             patch('empirical.v24.online_blend_brier.blend_evaluate', return_value=self.blend):
            with self.assertRaises(ValueError):
                evaluate(self.source)

    def test_report_and_cli(self):
        saved = json.loads(Path('validation/online_blend_brier/development.json').read_text())
        for key, value in self.result.items():
            self.assertEqual(saved[key], value)
        self.assertFalse(saved['held_out_validation_established'])
        self.assertFalse(saved['whole_society_validated'])
        self.assertFalse(saved['source_verification']['external_source_authentication'])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'report.json'
            command = [sys.executable, '-B', '-m', 'empirical.v24.online_blend_brier', '--output', str(path)]
            completed = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertEqual(path.read_bytes(), Path('validation/online_blend_brier/development.json').read_bytes())
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            protected = ROOT/'online-blend-brier-protected-test.json'
            self.assertFalse(protected.exists())
            self.assertNotEqual(subprocess.run(command[:-1]+[str(protected)], capture_output=True).returncode, 0)
            self.assertFalse(protected.exists())


if __name__ == '__main__':
    unittest.main()
