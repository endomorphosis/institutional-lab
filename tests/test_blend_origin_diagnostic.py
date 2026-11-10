import copy
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.v22.evaluate import ROOT
from empirical.v24.blend_origin_diagnostic import STATES, summarize
from empirical.v24.online_blend_brier import BASELINES, METHODS, evaluate
from institutional_lab.empirical_exit_game import _hash


class BlendOriginTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matched = evaluate(ROOT / 'sources/monthly.csv')
        cls.result = summarize(cls.matched)

    def test_means_counts_and_weighted_reconciliation(self):
        records = self.matched['endpoints']
        for state in STATES:
            got = self.result['by_origin'][state]
            for method in METHODS:
                scores = [F(r['models'][method]['by_state'][state]['excess_brier']) for r in records]
                self.assertEqual(F(got['mean_excess_brier'][method]), sum(scores) / len(scores))
            for base in BASELINES:
                deltas = [F(r['models']['online_blend']['by_state'][state]['excess_brier']) -
                          F(r['models'][base]['by_state'][state]['excess_brier']) for r in records]
                c = got['online_blend_vs_baselines'][base]
                self.assertEqual([F(x['difference']) for x in c['endpoint_differences']], deltas)
                self.assertEqual(F(c['mean_difference']), sum(deltas) / len(deltas))
                self.assertEqual((c['wins'], c['ties'], c['losses']),
                                 (sum(d < 0 for d in deltas), sum(d == 0 for d in deltas), sum(d > 0 for d in deltas)))
        for weighting, methods in self.result['weighted_state_contributions'].items():
            for base, values in methods.items():
                paired = (self.matched['pooled_online_blend_minus_baseline_excess_brier'][base]
                          if weighting == 'pooled_realized_core' else
                          self.matched['online_blend_vs_baselines'][weighting][base]['mean_excess_brier_difference'])
                self.assertEqual(sum(map(F, values.values())), F(paired))
                key = {'origin_stock_weighted_mean': 'origin_stock_weights',
                       'realized_core_origin_weighted_mean': 'realized_core_origin_weights',
                       'pooled_realized_core': 'realized_core_origin_weights'}.get(weighting)
                masses = [F(r['realized_core_mass_thousands']) if weighting == 'pooled_realized_core' else F(1) for r in records]
                for j, state in enumerate(STATES):
                    direct = sum(masses[i] * (F(1, 3) if key is None else F(r[key][j])) *
                                 (F(r['models']['online_blend']['by_state'][state]['excess_brier']) -
                                  F(r['models'][base]['by_state'][state]['excess_brier']))
                                 for i, r in enumerate(records)) / sum(masses)
                    self.assertEqual(F(values[state]), direct)

    def test_nonmutation_order_and_bad_inputs(self):
        before = copy.deepcopy(self.matched)
        self.assertEqual(self.result['matched_report_hash'], _hash(before))
        reversed_report = copy.deepcopy(before)
        reversed_report['endpoints'].reverse()
        reversed_result = summarize(reversed_report)
        self.assertEqual(reversed_result['by_origin'], self.result['by_origin'])
        self.assertEqual(reversed_result['weighted_state_contributions'], self.result['weighted_state_contributions'])
        self.assertEqual(self.matched, before)
        for kind in ('empty', 'duplicate', 'same_origin', 'bad_weight', 'zero_mass', 'bad_summary'):
            bad = copy.deepcopy(before)
            if kind == 'empty': bad['endpoints'] = []
            if kind == 'duplicate': bad['endpoints'][1] = copy.deepcopy(bad['endpoints'][0])
            if kind == 'same_origin': bad['endpoints'][1]['origin_month'] = bad['endpoints'][0]['origin_month']
            if kind == 'bad_weight': bad['endpoints'][0]['origin_stock_weights'] = ['1', '1', '-1']
            if kind == 'bad_summary': bad['online_blend_vs_baselines']['equal_row_mean']['lagged']['mean_excess_brier_difference'] = '100'
            if kind == 'zero_mass': bad['endpoints'][0]['realized_core_mass_thousands'] = '0'
            with self.subTest(kind=kind), self.assertRaises(ValueError): summarize(bad)

    def test_retained_report_cli_and_guards(self):
        retained = json.loads((ROOT.parents[1] / 'validation/blend_origin/development.json').read_text())
        bare = copy.deepcopy(retained)
        del bare['source_verification'], bare['labor_csv_sha256']
        self.assertEqual(bare, self.result)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'report.json'
            cmd = [sys.executable, '-m', 'empirical.v24.blend_origin_diagnostic', '--output', str(output)]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertEqual(json.loads(output.read_text()), retained)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            guarded = ROOT / 'sources' / 'forbidden-origin-test.json'
            self.assertNotEqual(subprocess.run(cmd[:-1] + [str(guarded)], capture_output=True).returncode, 0)
            self.assertFalse(guarded.exists())


if __name__ == '__main__':
    unittest.main()
