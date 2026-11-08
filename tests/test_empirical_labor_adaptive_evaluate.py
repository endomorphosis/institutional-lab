"""Retrospective, previously inspected development evaluation tests."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.v22.adaptive_evaluate import METHODS, SCORES, evaluate
from empirical.v22.evaluate import ROOT, load_rows


class AdaptiveEvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = load_rows(ROOT / 'sources/monthly.csv')

    def test_future_changes_cannot_affect_earlier_predictions(self):
        original = evaluate(self.rows)
        altered = deepcopy(self.rows)
        # Change July's core flow, which can first influence August's matrix.
        altered[31]['EE'] += 1000
        changed = evaluate(altered)
        self.assertEqual(original['months'][:6], changed['months'][:6])
        self.assertEqual(original['months'][6]['matrices'], changed['months'][6]['matrices'])
        self.assertNotEqual(original['months'][7]['matrices']['adaptive'],
                            changed['months'][7]['matrices']['adaptive'])

    def test_expanding_chronology_and_preserved_losses(self):
        output = evaluate(self.rows)
        self.assertFalse(output['held_out_validation_established'])
        self.assertFalse(output['whole_society_validated'])
        self.assertEqual(len(output['metrics']), 16)
        for index, row in enumerate(output['months']):
            self.assertEqual(len(row['adaptive_fit']['training_months']), 24 + index)
            self.assertEqual(row['adaptive_fit']['training_months'][-1], self.rows[24+index]['month'])
            self.assertTrue(all(abs(v) < 1e-7 for v in row['recursive_accounting_residuals'].values()))
        self.assertFalse(output['comparisons']['transition_probability']['lagged']['adaptive_better'])
        self.assertFalse(output['comparisons']['closed_one_step']['persistence']['adaptive_better'])
        self.assertFalse(output['comparisons']['recursive_closed']['lagged']['adaptive_better'])

    def test_invalid_split_and_sensitivity_parameter(self):
        for malformed in (self.rows[:-1], [None], [{}], None):
            with self.assertRaises(ValueError):
                evaluate(malformed)
        with self.assertRaises(ValueError):
            evaluate(self.rows, half_life_months=0)
        original = evaluate(self.rows)
        other = evaluate(self.rows, half_life_months=6)
        self.assertNotEqual(original['metrics'], other['metrics'])
        self.assertEqual(other['half_life_months'], 6)

    def test_cli_report_and_overwrite_protection(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'adaptive.json'
            cmd = [sys.executable, '-m', 'empirical.v22.adaptive_evaluate', '--output', str(output)]
            first = subprocess.run(cmd, text=True, capture_output=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            report = json.loads(output.read_text())
            self.assertIn('source_csv_sha256', report)
            self.assertIn('source_manifest', report)
            before = output.read_bytes()
            second = subprocess.run(cmd, text=True, capture_output=True)
            self.assertNotEqual(second.returncode, 0)
            self.assertEqual(output.read_bytes(), before)
            invalid_output = Path(directory) / 'invalid.json'
            invalid = subprocess.run(cmd[:-1] + [str(invalid_output), '--half-life-months', 'nan'],
                                     text=True, capture_output=True)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertIn('invalid mass', invalid.stderr)
            self.assertFalse(invalid_output.exists())
