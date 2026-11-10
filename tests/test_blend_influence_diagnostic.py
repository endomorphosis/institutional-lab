import copy
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.v22.evaluate import ROOT
from empirical.v24.blend_influence_diagnostic import summarize
from empirical.v24.online_blend_brier import BASELINES, WEIGHTINGS, evaluate
from institutional_lab.empirical_exit_game import _hash


class BlendInfluenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matched = evaluate(ROOT / 'sources/monthly.csv')
        cls.result = summarize(cls.matched)

    def test_each_omission_direct_recomputation(self):
        """Recompute each retained weighted mean directly, not by subtraction."""
        records = self.matched['endpoints']
        for weighting in (*WEIGHTINGS, 'pooled_realized_core'):
            row = 'realized_core_origin_weighted_mean' if weighting == 'pooled_realized_core' else weighting
            def weight(r):
                return F(r['realized_core_mass_thousands']) if weighting == 'pooled_realized_core' else F(1)
            for base in BASELINES:
                c = self.result['comparisons'][weighting][base]
                def direct(rs):
                    return sum(weight(r) * (F(r['models']['online_blend'][row]['excess_brier']) -
                                          F(r['models'][base][row]['excess_brier'])) for r in rs) / sum(weight(r) for r in rs)
                self.assertEqual(F(c['full_difference']), direct(records))
                vals = []
                for i, omission in enumerate(c['omissions']):
                    self.assertEqual((omission['origin_month'], omission['target_month']),
                                     (records[i]['origin_month'], records[i]['target_month']))
                    expected = direct(records[:i] + records[i+1:])
                    self.assertEqual(F(omission['remaining_difference']), expected)
                    vals.append(expected)
                self.assertEqual(F(c['minimum_remaining_difference']), min(vals))
                self.assertEqual(F(c['maximum_remaining_difference']), max(vals))
                counts = {'blend_better': sum(x < 0 for x in vals), 'tie': sum(x == 0 for x in vals),
                          'baseline_better': sum(x > 0 for x in vals)}
                self.assertEqual(c['remaining_direction_counts'], counts)
                sign = lambda x: (x > 0) - (x < 0)
                self.assertEqual(c['direction_changes'], sum(sign(v) != sign(direct(records)) for v in vals))
                self.assertEqual(F(c['full_difference']),
                    F(self.matched['pooled_online_blend_minus_baseline_excess_brier'][base])
                    if weighting == 'pooled_realized_core' else
                    F(self.matched['online_blend_vs_baselines'][weighting][base]['mean_excess_brier_difference']))

    def test_nonmutation_provenance_and_reordering(self):
        original = copy.deepcopy(self.matched)
        summarize(self.matched)
        self.assertEqual(original, self.matched)
        self.assertEqual(self.result['matched_report_hash'], _hash(original))
        reversed_input = copy.deepcopy(original)
        reversed_input['endpoints'].reverse()
        changed = summarize(reversed_input)
        self.assertEqual(changed['comparisons'], self.result['comparisons'])
        self.assertNotEqual(changed['matched_report_hash'], self.result['matched_report_hash'])

    def test_tie_and_edge_cases(self):
        report = copy.deepcopy(self.matched)
        report['endpoints'] = report['endpoints'][:2]
        for r in report['endpoints']:
            for weighting in WEIGHTINGS:
                for base in BASELINES:
                    r['models'][base][weighting]['excess_brier'] = r['models']['online_blend'][weighting]['excess_brier']
        result = summarize(report)
        for methods in result['comparisons'].values():
            for c in methods.values():
                self.assertEqual(c['full_direction'], 'tie')
                self.assertEqual(c['remaining_direction_counts'], {'blend_better': 0, 'tie': 2, 'baseline_better': 0})
                self.assertEqual(c['direction_changes'], 0)
        for variant in ('empty', 'single', 'duplicate', 'same_origin', 'zero_mass'):
            bad = copy.deepcopy(report)
            if variant == 'empty': bad['endpoints'] = []
            if variant == 'single': bad['endpoints'].pop()
            if variant == 'duplicate': bad['endpoints'][1] = copy.deepcopy(bad['endpoints'][0])
            if variant == 'same_origin': bad['endpoints'][1]['origin_month'] = bad['endpoints'][0]['origin_month']
            if variant == 'zero_mass': bad['endpoints'][0]['realized_core_mass_thousands'] = '0'
            with self.subTest(variant=variant), self.assertRaises(ValueError): summarize(bad)

    def test_retained_report_and_cli_guards(self):
        retained = json.loads((ROOT.parents[1] / 'validation/blend_influence/development.json').read_text())
        expected = copy.deepcopy(retained)
        del expected['source_verification'], expected['labor_csv_sha256']
        self.assertEqual(expected, self.result)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'report.json'
            cmd = [sys.executable, '-m', 'empirical.v24.blend_influence_diagnostic', '--output', str(output)]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertEqual(json.loads(output.read_text()), retained)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            guarded = ROOT / 'sources' / 'forbidden-influence-test.json'
            self.assertNotEqual(subprocess.run(cmd[:-1] + [str(guarded)], capture_output=True).returncode, 0)
            self.assertFalse(guarded.exists())


if __name__ == '__main__':
    unittest.main()
