"""Exploratory rolling-origin chronology and arithmetic, not holdout validation."""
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
from empirical.v22.rolling_origin_evaluate import evaluate, main, METHODS
from empirical.v22.evaluate import ROOT, load_rows


class RollingOriginTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.rows=load_rows(ROOT/'sources/monthly.csv')

    def test_counts_dates_and_fits(self):
        out=evaluate(self.rows)
        for h,count,last_origin in ((1,24,'2024-11'),(3,22,'2024-09'),(6,19,'2024-06'),(12,13,'2023-12')):
            section=out['by_horizon'][str(h)]
            self.assertEqual(section['origin_count'],count)
            self.assertEqual(section['origins'][0],'2022-12')
            self.assertEqual(section['origins'][-1],last_origin)
            self.assertEqual(section['endpoints'][-1]['target_month'],'2024-12')
            self.assertEqual(out['common_origin_subset'][str(h)]['origin_count'],13)
            for row in section['endpoints']:
                self.assertEqual(self.rows.index(next(r for r in self.rows if r['month']==row['target_month']))-
                                 self.rows.index(next(r for r in self.rows if r['month']==row['origin_month'])),h)
        for index,origin in enumerate(out['origins']):
            self.assertEqual(len(origin['training_months']),12+index)
            self.assertEqual(origin['training_months'][0],'2022-01')
            self.assertEqual(origin['training_months'][-1],origin['origin_month'])
            self.assertEqual(origin['fits']['expanding_pooled']['months'],12+index)
            self.assertEqual(origin['fits']['lagged']['months'],1)

    def test_future_perturbations_no_leak_and_no_mutation(self):
        before=deepcopy(self.rows);original=evaluate(self.rows);altered=deepcopy(self.rows)
        for row in altered[25:]: row['E']+=10000;row['EE']+=5000
        changed=evaluate(altered)
        self.assertEqual(original['origins'][:13],changed['origins'][:13])
        for h in ('1','3','6','12'):
            for left,right in zip(original['by_horizon'][h]['endpoints'],changed['by_horizon'][h]['endpoints']):
                if left['origin_month'] <= '2023-12':
                    self.assertEqual(left['predicted_stocks_thousands'],right['predicted_stocks_thousands'])
        self.assertNotEqual(original['by_horizon']['12']['metrics'],changed['by_horizon']['12']['metrics'])
        self.assertEqual(self.rows,before)

    def test_every_origin_cutoff_blocks_later_observations(self):
        original=evaluate(self.rows)
        for cutoff in range(12,len(self.rows)-1):
            with self.subTest(origin=self.rows[cutoff]['month']):
                altered=deepcopy(self.rows)
                for row in altered[cutoff+1:]:
                    row['E']+=10000
                    row['EE']+=5000
                changed=evaluate(altered)
                count=cutoff-11
                self.assertEqual(original['origins'][:count],changed['origins'][:count])
                for horizon in ('1','3','6','12'):
                    for left,right in zip(original['by_horizon'][horizon]['endpoints'],
                                          changed['by_horizon'][horizon]['endpoints']):
                        if left['origin_month'] <= self.rows[cutoff]['month']:
                            self.assertEqual(left['predicted_stocks_thousands'],right['predicted_stocks_thousands'])

    def test_analytical_aggregation_common_subset_and_errors(self):
        out=evaluate(self.rows)
        common=set(out['by_horizon']['12']['origins'])
        for h in ('1','3','6','12'):
            endpoints=out['by_horizon'][h]['endpoints']
            for section,records in ((out['by_horizon'][h],endpoints),
                  (out['common_origin_subset'][h],[r for r in endpoints if r['origin_month'] in common])):
                for method in METHODS:
                    signed=[[p-o for p,o in zip(r['predicted_stocks_thousands'][method],r['observed_stocks_thousands'])] for r in records]
                    metric=section['metrics'][method]
                    self.assertAlmostEqual(metric['mae'],sum(abs(v) for row in signed for v in row)/(3*len(records)))
                    for i,state in enumerate(('E','U','N')):
                        self.assertAlmostEqual(metric['mae_by_cell'][state],sum(abs(r[i]) for r in signed)/len(records))
                        self.assertAlmostEqual(metric['mean_signed_error_by_cell'][state],sum(r[i] for r in signed)/len(records))
                    for row,expected in zip(records,signed): self.assertEqual(row[method]['signed_error'],expected)
        self.assertNotIn('metrics',out) # no cross-horizon headline
        self.assertFalse(out['held_out_validation_established'])

    def test_invalid_inputs(self):
        for rows in (None,[],[{}],[None],self.rows[:-1],list(reversed(self.rows))):
            with self.assertRaises(ValueError): evaluate(rows)
        bad=deepcopy(self.rows);bad[0]['EE']=float('nan')
        with self.assertRaises(ValueError): evaluate(bad)

    def test_cli_source_output_guards(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'report.json'
            cmd=[sys.executable,'-m','empirical.v22.rolling_origin_evaluate','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True)
            self.assertEqual(run.returncode,0,run.stderr)
            data=json.loads(output.read_text());self.assertIn('source_manifest',data)
            self.assertEqual(len(data['source_csv_sha256']),64)
            before=output.read_bytes()
            self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            self.assertEqual(output.read_bytes(),before)
            rejected=Path(directory)/'rejected.json'
            with patch('sys.argv',['rolling','--output',str(rejected)]), patch('empirical.v22.rolling_origin_evaluate.verify_sources',side_effect=ValueError('source mismatch')), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit): main()
            self.assertFalse(rejected.exists())
            with patch('sys.argv',['rolling','--output',str(ROOT/'forbidden.json')]), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit): main()
            self.assertFalse((ROOT/'forbidden.json').exists())
