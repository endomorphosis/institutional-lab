import copy
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.v22.evaluate import ROOT
from empirical.v24.blend_reliability_bins import _bin_index, _bin_summary, summarize
from empirical.v24.online_blend_brier import BASELINES, METHODS, evaluate
from empirical.v24.rolling_share_forecast import evaluate as forecast
from institutional_lab.empirical_exit_game import _hash

STATES = ('E', 'U', 'N')


class ReliabilityBinsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matched = evaluate(ROOT / 'sources/monthly.csv')
        cls.forecasts = forecast(ROOT / 'sources/monthly.csv')
        cls.result = summarize(cls.matched, cls.forecasts)

    def test_exact_bins_and_all_components(self):
        origins = {r['origin_month']: r for r in self.forecasts['origins']}
        for i, state in enumerate(STATES):
            for j, dest in enumerate(STATES):
                for method in METHODS:
                    pairs = []
                    for e in self.matched['endpoints']:
                        matrix = (e['online_blend_prediction']['transition_matrix'] if method == 'online_blend'
                                  else origins[e['origin_month']]['matrices'][method])
                        p, q = F(matrix[i][j]), F(e['observed_transition_rows'][i][j])
                        pairs.append((p, q))
                    result = self.result['cells'][state][dest][method]
                    self.assertEqual(sum(b['count'] for b in result['bins']), 24)
                    for k, b in enumerate(result['bins']):
                        chosen = [(p, q) for p, q in pairs if F(k, 10) <= p and
                                  (p <= F(k+1, 10) if k == 9 else p < F(k+1, 10))]
                        self.assertEqual(b['count'], len(chosen))
                        self.assertEqual(F(b['lower']), F(k,10)); self.assertEqual(F(b['upper']), F(k+1,10))
                        self.assertEqual(b['upper_inclusive'], k == 9)
                        if not chosen:
                            self.assertIsNone(b['mean_prediction']); self.assertIsNone(b['mean_squared_residual'])
                            continue
                        n = len(chosen); errors = [p-q for p,q in chosen]; mean = sum(errors)/n
                        self.assertEqual(F(b['mean_prediction']), sum(p for p,q in chosen)/n)
                        self.assertEqual(F(b['mean_observed_share']), sum(q for p,q in chosen)/n)
                        self.assertEqual(F(b['mean_signed_residual']), mean)
                        self.assertEqual(F(b['mean_squared_residual']), sum(e*e for e in errors)/n)
                        self.assertEqual(F(b['mean_centered_residual_square']), sum((e-mean)**2 for e in errors)/n)
                    mse = sum((p-q)**2 for p,q in pairs)/len(pairs)
                    self.assertEqual(F(result['mean_squared_residual']), mse)
                    self.assertEqual(F(result['weighted_squared_bin_mean_residual']) +
                                     F(result['weighted_within_bin_residual_variation']), mse)

    def test_cancellation_does_not_erase_within_bin_error(self):
        b = _bin_summary(4, [(F(45,100), F(40,100)), (F(45,100), F(50,100))])
        self.assertEqual(b['mean_signed_residual'], 0)
        self.assertEqual(b['mean_squared_residual'], F(1,400))
        self.assertEqual(b['mean_centered_residual_square'], F(1,400))
        self.assertIsNone(_bin_summary(0, [])['mean_signed_residual'])
        low = _bin_summary(2, [(F(1,4), F(1,5))])
        high = _bin_summary(7, [(F(3,4), F(4,5))])
        self.assertEqual((low['mean_signed_residual'] + high['mean_signed_residual']) / 2, 0)
        self.assertGreater((low['mean_signed_residual'] ** 2 + high['mean_signed_residual'] ** 2) / 2, 0)
        self.assertEqual(low['mean_centered_residual_square'], 0)
        self.assertEqual(high['mean_centered_residual_square'], 0)

    def test_boundaries_and_no_mutation(self):
        self.assertEqual([_bin_index(F(x, 10)) for x in range(11)], list(range(10)) + [9])
        self.assertEqual(_bin_index(F(999,10000)), 0)
        for p in (F(-1,10), F(11,10)):
            with self.assertRaises(ValueError): _bin_index(p)
        before = copy.deepcopy((self.matched, self.forecasts))
        reversed_matched = copy.deepcopy(self.matched)
        reversed_matched['endpoints'].reverse()
        reverse = summarize(reversed_matched, self.forecasts)
        self.assertEqual(reverse['cells'], self.result['cells'])
        self.assertEqual((self.matched, self.forecasts), before)
        self.assertEqual(self.result['matched_report_hash'], _hash(self.matched))
        bad = copy.deepcopy(self.forecasts); bad['origins'][0]['origin_month'] = 'bad'
        with self.assertRaises(ValueError): summarize(self.matched, bad)

    def test_retained_cli_and_protection(self):
        retained = json.loads((ROOT.parents[1] / 'validation/blend_reliability_bins/development.json').read_text())
        bare = copy.deepcopy(retained); del bare['source_verification'], bare['labor_csv_sha256']
        self.assertEqual(bare, self.result)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'result.json'
            cmd = [sys.executable, '-m', 'empirical.v24.blend_reliability_bins', '--output', str(output)]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertEqual(json.loads(output.read_text()), retained)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            forbidden = ROOT / 'sources' / 'forbidden-reliability-test.json'
            self.assertNotEqual(subprocess.run(cmd[:-1] + [str(forbidden)], capture_output=True).returncode, 0)
            self.assertFalse(forbidden.exists())


if __name__ == '__main__': unittest.main()
