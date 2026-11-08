"""Ex-post decomposition identities and strict separation from forecasts."""
from copy import deepcopy
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from institutional_lab.empirical_labor_diagnostics import decompose_endpoint, reconcile_scope_path
from empirical.v22.scope_diagnostic import evaluate, main
from empirical.v22.rolling_origin_evaluate import evaluate as original_evaluate
from empirical.v22.evaluate import ROOT, load_rows


class ScopeDiagnosticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=load_rows(ROOT/'sources/monthly.csv')

    def test_analytical_decomposition(self):
        out=decompose_endpoint((20,30,50),(30,30,60))
        self.assertEqual(out['ex_post_mass_matched_stocks'],(24,36,60))
        self.assertEqual(out['composition_signed_error'],(-6,6,0))
        self.assertEqual(out['total_component_signed_error'],(-4,-6,-10))
        self.assertEqual(out['raw_signed_error'],(-10,0,-10))
        self.assertEqual(out['additive_residual'],(0,0,0))
        self.assertEqual(sum(out['composition_signed_error']),0)
        self.assertEqual(sum(out['total_component_signed_error']),-20)
        self.assertNotEqual(sum(map(abs,out['raw_signed_error'])),
            sum(map(abs,out['composition_signed_error']))+sum(map(abs,out['total_component_signed_error'])))

    def test_edge_validation_scale_first_and_immutability(self):
        for p,o in (((0,0,0),(1,0,0)),((1,0,0),(0,0,0)),((True,0,0),(1,2,3)),
                    ((float('nan'),0,0),(1,2,3)),((1,2),(1,2,3))):
            with self.assertRaises(ValueError):decompose_endpoint(p,o)
        p=[1e200,2e200,3e200];o=[3e200,4e200,5e200];before=deepcopy((p,o))
        result=decompose_endpoint(p,o)
        self.assertEqual((p,o),before)
        self.assertLess(max(map(abs,result['additive_residual'])),1e190)
        equal=decompose_endpoint((1,0,0),(1,0,0))
        self.assertEqual(equal['raw_signed_error'],(0,0,0))

    def test_scope_ledger_identity_and_signed_controls(self):
        source=deepcopy(self.rows[:3]);source[1]['OE']=-10
        result=reconcile_scope_path(source)
        self.assertAlmostEqual(result['observed_total_change'],result['cumulative_net_scope']+result['cumulative_source_reconciliation'])
        self.assertAlmostEqual(result['identity_residual'],0)
        for row in result['months']:
            self.assertAlmostEqual(row['total_change'],row['net_scope']+row['source_reconciliation'])
        for bad in ([],[source[0]],None,[source[0],source[0]],[source[0],source[2]]):
            with self.assertRaises(ValueError):reconcile_scope_path(bad)

    def test_original_forecasts_and_all_identities(self):
        before=deepcopy(self.rows);out=evaluate(self.rows);original=original_evaluate(self.rows)
        self.assertEqual(self.rows,before)
        for h,section in out['by_horizon'].items():
            self.assertEqual(section['origin_count'],original['by_horizon'][h]['origin_count'])
            self.assertEqual(out['common_origin_subset'][h]['origin_count'],13)
            for actual,old in zip(section['endpoints'],original['by_horizon'][h]['endpoints']):
                self.assertEqual(actual['predicted_stocks_thousands'],old['predicted_stocks_thousands'])
                for diagnostic in actual['diagnostics'].values():
                    self.assertLess(max(map(abs,diagnostic['additive_residual'])),1e-7)
                    self.assertLess(abs(diagnostic['total_mismatch_identity_residual']),1e-7)
            for method in section['metrics']:
                self.assertEqual(section['metrics'][method]['raw'],original['by_horizon'][h]['metrics'][method])
        self.assertNotIn('total_component',out['by_horizon']['1']['adaptive_vs_persistence'])

    def test_future_data_only_changes_expost_diagnostics(self):
        original=evaluate(self.rows)
        for cutoff in (12,18,30):
            altered=deepcopy(self.rows)
            for row in altered[cutoff+1:]:row['E']+=1000;row['EE']+=500;row['OE']+=100
            changed=evaluate(altered)
            changed_diagnostics=False
            for h in original['by_horizon']:
                for old,new in zip(original['by_horizon'][h]['endpoints'],changed['by_horizon'][h]['endpoints']):
                    if old['origin_month']<=self.rows[cutoff]['month']:
                        self.assertEqual(old['predicted_stocks_thousands'],new['predicted_stocks_thousands'])
                        changed_diagnostics|=old['diagnostics']!=new['diagnostics']
            self.assertTrue(changed_diagnostics)

    def test_cli_source_and_output_guards(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v22.scope_diagnostic','--output',str(output)]
            first=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(first.returncode,0,first.stderr)
            data=json.loads(output.read_text());self.assertIn('source_manifest',data)
            before=output.read_bytes();self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(output.read_bytes(),before)
            rejected=Path(directory)/'rejected.json'
            with patch('sys.argv',['diagnostic','--output',str(rejected)]),patch('empirical.v22.scope_diagnostic.verify_sources',side_effect=ValueError('source mismatch')),contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):main()
            self.assertFalse(rejected.exists())
