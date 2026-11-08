"""Pre-origin fit windows and deterministic sensitivity, not model selection."""
from copy import deepcopy
import contextlib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from empirical.v22.window_sensitivity import evaluate,main
from empirical.v22.evaluate import ROOT,load_rows
from institutional_lab.empirical_labor import fit_transitions


class WindowSensitivityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=load_rows(ROOT/'sources/monthly.csv')

    def test_exact_windows_and_exposures(self):
        out=evaluate(self.rows)
        for name,case in out['cases'].items():
            n=case['window_months'];months=case['training_months']
            self.assertEqual(len(months),n);self.assertEqual(months[-1],'2023-12')
            self.assertEqual(months[0],{12:'2023-01',18:'2022-07',24:'2022-01'}[n])
            if case['estimator']=='pooled':
                self.assertEqual(case['fit'],fit_transitions(self.rows[25-n:25]))
            else:self.assertEqual(case['fit']['half_life_months'],12)
            self.assertEqual(set(case['endpoints']),{'1','3','6','12'})

    def test_future_rows_cannot_affect_fits_or_predictions(self):
        before=deepcopy(self.rows);out=evaluate(self.rows);altered=deepcopy(self.rows)
        for row in altered[25:]:row['EE']+=5000;row['E']+=10000
        changed=evaluate(altered)
        self.assertEqual(out['deterministic_between_fit_spread'],changed['deterministic_between_fit_spread'])
        self.assertEqual(out['matrix_entry_sensitivity_range'],changed['matrix_entry_sensitivity_range'])
        for name,case in out['cases'].items():
            self.assertEqual(case['fit'],changed['cases'][name]['fit'])
            for h,endpoint in case['endpoints'].items():
                other=changed['cases'][name]['endpoints'][h]
                self.assertEqual(endpoint['predicted_stocks_thousands'],other['predicted_stocks_thousands'])
                self.assertEqual(endpoint['conditional_synthetic_moments'],other['conditional_synthetic_moments'])
                self.assertNotEqual(endpoint['stock_errors'],other['stock_errors'])
        self.assertEqual(self.rows,before)

    def test_ranges_extremizers_error_arithmetic_and_no_averaging(self):
        out=evaluate(self.rows)
        for h,summary in out['deterministic_between_fit_spread'].items():
            for j in range(3):
                values={name:c['endpoints'][h]['conditional_synthetic_moments']['mean'][j] for name,c in out['cases'].items()}
                self.assertEqual(summary['synthetic_expected_count_min'][j],min(values.values()))
                self.assertEqual(summary['synthetic_expected_count_max'][j],max(values.values()))
                for fit in summary['synthetic_expected_count_min_fit_ids'][j]:self.assertEqual(values[fit],min(values.values()))
            for case in out['cases'].values():
                endpoint=case['endpoints'][h]
                expected=[p-o for p,o in zip(endpoint['predicted_stocks_thousands'],endpoint['observed_stocks_thousands'])]
                self.assertEqual(expected,endpoint['stock_errors']['signed_error'])
                self.assertEqual(sum(map(abs,expected))/3,endpoint['stock_errors']['mae'])
        self.assertNotIn('model_weights',out)
        self.assertEqual(len(out['cases']),6)
        self.assertNotIn('persistence',out['cases'])
        self.assertIn('persistence',out)
        self.assertEqual(out['cases']['adaptive_24']['endpoints']['12']['target_month'],'2024-12')
        self.assertFalse(out['held_out_validation_established'])
        self.assertEqual(out['persistence']['12']['conditional_synthetic_moments']['covariance'],((0.,0.,0.),)*3)

    def test_invalid_rows_and_cli_reproducibility_guards(self):
        for rows in (None,[],[None],[{}],self.rows[:-1]):
            with self.assertRaises(ValueError):evaluate(rows)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v22.window_sensitivity','--output',str(path)]
            result=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(result.returncode,0,result.stderr)
            report=json.loads(path.read_text());expected=json.loads(json.dumps(evaluate(self.rows)))
            self.assertEqual(report['cases'],expected['cases'])
            self.assertEqual(report['source_csv_sha256'],hashlib.sha256((ROOT/'sources/monthly.csv').read_bytes()).hexdigest())
            retained=path.read_bytes();self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(path.read_bytes(),retained)
            rejected=Path(directory)/'rejected.json'
            with patch('sys.argv',['window','--output',str(rejected)]),patch('empirical.v22.window_sensitivity.verify_sources',side_effect=ValueError('source mismatch')),contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):main()
            self.assertFalse(rejected.exists())
            with patch('sys.argv',['window','--output',str(ROOT/'forbidden.json')]),contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):main()
