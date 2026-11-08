"""Fixed-origin numerical/chronology tests, not independent empirical validation."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from institutional_lab.empirical_labor import IDENTITY, forecast_closed
from empirical.v22.fixed_origin_evaluate import evaluate, main
from empirical.v22.evaluate import ROOT, TRAIN, load_rows


class ClosedForecastTests(unittest.TestCase):
    def test_matrix_powers_and_accounting(self):
        matrix=((.5,.5,0),(0,1,0),(0,0,1))
        out=forecast_closed((80,20,5),matrix,4)
        for index,row in enumerate(out['months'],1):
            e=80*.5**index
            self.assertEqual(row['stocks'],(e,100-e,5))
            self.assertAlmostEqual(row['accounting_residual'],0)
            self.assertAlmostEqual(row['cumulative_accounting_residual'],0)
            self.assertAlmostEqual(sum(sum(r) for r in row['core_flows']),105)

    def test_zero_and_identity_immutable(self):
        stocks=[10,20,30];matrix=[list(r) for r in IDENTITY]
        before=deepcopy((stocks,matrix))
        zero=forecast_closed(stocks,matrix,0)
        self.assertEqual(zero['months'],[])
        self.assertEqual(zero['final'],(10,20,30))
        out=forecast_closed(stocks,matrix,12)
        self.assertEqual(out['final'],(10,20,30))
        self.assertEqual((stocks,matrix),before)
        stocks[0]=999;matrix[0][0]=0
        self.assertEqual(out['initial'],(10,20,30))
        self.assertEqual(out['matrix'],IDENTITY)

    def test_bad_inputs(self):
        for value in (-1,1201,True,1.,None,'12'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                forecast_closed((1,2,3),IDENTITY,value)
        for stocks in ((-1,2,3),(True,2,3),(float('nan'),0,0),(1,2),(1e308,1e308,0)):
            with self.assertRaises(ValueError): forecast_closed(stocks,IDENTITY,0)
        for matrix in (None,((1,0,0),)*2,((2,0,0),)*3):
            with self.assertRaises(ValueError): forecast_closed((1,2,3),matrix,0)


class FixedOriginEvaluationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.rows=load_rows(ROOT/'sources/monthly.csv')

    def test_future_changes_do_not_change_any_forecast(self):
        before=deepcopy(self.rows)
        original=evaluate(self.rows)
        changed=deepcopy(self.rows)
        for row in changed[25:]:
            row['EE']+=10000
            row['E']+=5000
        other=evaluate(changed)
        self.assertEqual(original['forecasts'],other['forecasts'])
        self.assertEqual(original['fits'],other['fits'])
        self.assertNotEqual(original['metrics'],other['metrics'])
        self.assertEqual(self.rows,before)

    def test_fit_windows_and_unfavorable_results(self):
        out=evaluate(self.rows)
        self.assertEqual(tuple(out['training_months']),TRAIN)
        self.assertEqual(tuple(out['fits']['adaptive']['training_months']),TRAIN)
        self.assertEqual(out['fits']['fixed']['months'],24)
        self.assertEqual(out['fits']['lagged']['months'],1)
        self.assertFalse(out['held_out_validation_established'])
        self.assertFalse(out['comparisons']['persistence']['adaptive_better'])
        self.assertEqual([r['horizon_months'] for r in out['months']],list(range(1,13)))
        self.assertAlmostEqual(out['metrics']['persistence']['mae'],376.3611111111)

    def test_malformed_rows(self):
        for rows in (None,[],[{}],[None],self.rows[:-1]):
            with self.assertRaises(ValueError): evaluate(rows)

    def test_cli_source_guard_and_output(self):
        with tempfile.TemporaryDirectory() as directory:
            out=Path(directory)/'report.json'
            cmd=[sys.executable,'-m','empirical.v22.fixed_origin_evaluate','--output',str(out)]
            first=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(first.returncode,0,first.stderr)
            result=json.loads(out.read_text())
            self.assertIn('source_manifest',result)
            self.assertEqual(len(result['source_csv_sha256']),64)
            retained=out.read_bytes()
            second=subprocess.run(cmd,capture_output=True,text=True)
            self.assertNotEqual(second.returncode,0)
            self.assertEqual(out.read_bytes(),retained)
            rejected=Path(directory)/'rejected.json'
            with patch('sys.argv',['fixed_origin_evaluate','--output',str(rejected)]), \
                 patch('empirical.v22.fixed_origin_evaluate.verify_sources',side_effect=ValueError('source mismatch')):
                with self.assertRaises(SystemExit): main()
            self.assertFalse(rejected.exists())
