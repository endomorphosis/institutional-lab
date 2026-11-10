import copy
from fractions import Fraction as F
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.v22.evaluate import ROOT
from empirical.v24 import online_blend_log_score as module


class LogScoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = ROOT / 'sources/monthly.csv'
        cls.report = module.evaluate(cls.path)

    def test_decomposition_and_zero_convention(self):
        q = (F(1, 2), F(1, 3), F(1, 6))
        p = (F(1, 4), F(1, 4), F(1, 2))
        score = module.log_decomposition(p, q)
        expected = sum(-float(v) * math.log(float(u)) for u, v in zip(p, q))
        self.assertAlmostEqual(score['expected_log_loss'], expected, places=13)
        self.assertAlmostEqual(expected, score['observed_entropy'] + score['excess_log_loss'], places=13)
        self.assertEqual(module.log_decomposition(q, q)['excess_log_loss'], 0)
        self.assertEqual(module.log_decomposition((1, 0, 0), (1, 0, 0))['expected_log_loss'], 0)
        self.assertEqual(module.log_decomposition((1, 0, 0), q)['expected_log_loss'], module.POS_INF)

    def test_guards_and_extreme_probabilities(self):
        for bad in [(0, 0, 0), (-1, 1, 1), (0.5, 0.5, 0), (1, 0)]:
            with self.assertRaises(ValueError):
                module.log_decomposition(bad, (1, 0, 0))
        tiny = F(1, 2**120)
        score = module.log_decomposition((tiny, 1-tiny, 0), (1, 0, 0))
        self.assertAlmostEqual(score['expected_log_loss'], 120*math.log(2))
        with self.assertRaises(ValueError):
            module.log_decomposition((F(1, 10**400), 1-F(1, 10**400), 0), (1, 0, 0))

    def test_near_equal_probabilities_are_not_false_wins(self):
        denominator = 2**126
        a, b = 11038390649285754877701339507740558684, 15867947347510253566517212665019634862
        q = (F(a, denominator), F(b, denominator), F(denominator-a-b, denominator))
        p = (q[0] + F(1, denominator), q[1] - F(1, denominator), q[2])
        raw = module.log_decomposition(p, q)['excess_log_loss']
        self.assertLessEqual(abs(raw), 1e-12)
        # Raw arithmetic remains visible, but comparisons use tolerance.
        original = module.log_decomposition
        calls = 0
        def close_scores(predicted, observed):
            nonlocal calls
            calls += 1
            result = original(predicted, observed)
            if result['excess_log_loss'] != module.POS_INF:
                result['excess_log_loss'] = -5e-15 if (calls - 1) % 12 < 3 else 0.0
            return result
        with patch.object(module, 'log_decomposition', side_effect=close_scores):
            report = module.evaluate(self.path)
        injected = report['online_blend_vs_baselines'][module.WEIGHTINGS[0]]['expanding_pooled']['endpoint_differences'][0]['excess_log_loss_difference']
        self.assertNotEqual(injected, 0.0)
        self.assertLessEqual(abs(injected), 1e-12)
        for weighting in module.WEIGHTINGS:
            for baseline in ('expanding_pooled', 'lagged'):
                comparison = report['online_blend_vs_baselines'][weighting][baseline]
                self.assertEqual(comparison['wins'], 0)
                self.assertEqual(comparison['losses'], 0)
                self.assertEqual(comparison['numerically_indistinguishable'], 24)

    def test_infinite_aggregation_and_differences(self):
        finite = module.log_decomposition((1, 0, 0), (1, 0, 0))
        infinite = module.log_decomposition((0, 1, 0), (1, 0, 0))
        self.assertEqual(module.weighted_score([finite, infinite], [1, 0]), finite)
        self.assertEqual(module.weighted_score([finite, infinite], [F(1, 2)]*2)['expected_log_loss'], module.POS_INF)
        self.assertEqual(module.difference(module.POS_INF, module.POS_INF), module.UNDEFINED)
        self.assertEqual(module.difference(1., module.POS_INF), module.NEG_INF)
        self.assertEqual(module.difference(module.POS_INF, 1.), module.POS_INF)
        with self.assertRaises(ValueError):
            module.weighted_score([finite], [0])

    def test_independent_one_hot_and_aggregation(self):
        d = self.report
        self.assertEqual(d['endpoint_count'], 24)
        json.dumps(d, allow_nan=False)
        for endpoint in d['endpoints']:
            for method in module.METHODS:
                for i, state in enumerate('EUN'):
                    p = list(map(F, endpoint['transition_matrices'][method][i]))
                    q = list(map(F, endpoint['observed_transition_rows'][i]))
                    got = endpoint['models'][method]['by_state'][state]
                    if method == 'persistence':
                        self.assertEqual(got['expected_log_loss'], module.POS_INF)
                    else:
                        expected = sum(float(v) * -math.log(float(u)) for u, v in zip(p, q))
                        self.assertAlmostEqual(got['expected_log_loss'], expected, places=12)
                        self.assertAlmostEqual(expected, got['observed_entropy'] + got['excess_log_loss'], places=12)
                for weighting in module.WEIGHTINGS:
                    if method != 'persistence':
                        scores = endpoint['models'][method]['by_state']
                        weights = list(map(F, endpoint['weights'][weighting]))
                        for component in module.COMPONENTS:
                            expected = sum(float(weights[i])*scores[s][component] for i,s in enumerate('EUN'))
                            self.assertAlmostEqual(endpoint['models'][method][weighting][component], expected, places=12)
        for w in module.WEIGHTINGS:
            for m in module.METHODS:
                if m == 'persistence':
                    self.assertEqual(d['summary'][w][m]['excess_log_loss'], module.POS_INF)
                    continue
                for c in module.COMPONENTS:
                    self.assertAlmostEqual(d['summary'][w][m][c], sum(e['models'][m][w][c] for e in d['endpoints'])/24, places=12)
                paired = d['online_blend_vs_baselines'][w].get(m)
                if paired:
                    self.assertEqual(paired['wins'] + paired['numerically_indistinguishable'] + paired['losses'] + paired['undefined'], 24)
            self.assertEqual(d['online_blend_vs_baselines'][w]['persistence']['wins'], 24)
        masses = [float(F(e['realized_core_mass_thousands'])) for e in d['endpoints']]
        for m in module.METHODS:
            if m == 'persistence':
                continue
            expected = sum(mass*e['models'][m][module.WEIGHTINGS[2]]['excess_log_loss'] for mass,e in zip(masses,d['endpoints']))/sum(masses)
            self.assertAlmostEqual(d['pooled_realized_core_weighted_summary'][m]['excess_log_loss'], expected, places=12)

    def test_frozen_inputs_provenance_and_matching(self):
        original = module.brier_evaluate(self.path)
        before = copy.deepcopy(original)
        with patch.object(module, 'brier_evaluate', return_value=original):
            self.assertEqual(module.evaluate(self.path), self.report)
        self.assertEqual(before, original)
        for mutate in (lambda d: d.update(forecast_report_hash='bad'),
                       lambda d: d['endpoints'].pop(),
                       lambda d: d['endpoints'][0].update(target_month='2099-01'),
                       lambda d: d['endpoints'].append(d['endpoints'][0])):
            bad = copy.deepcopy(original)
            mutate(bad)
            with patch.object(module, 'brier_evaluate', return_value=bad):
                with self.assertRaises(ValueError):
                    module.evaluate(self.path)
        for endpoint, upstream in zip(self.report['endpoints'], original['endpoints']):
            self.assertEqual(endpoint['online_blend_prediction'], upstream['online_blend_prediction'])

    def test_cli_reproduce_overwrite_and_input_protection(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / 'report.json'
            command = [sys.executable, '-m', 'empirical.v24.online_blend_log_score', '--output', str(output)]
            run = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            report = json.loads(output.read_text())
            for key, value in self.report.items():
                self.assertEqual(report[key], value)
            contents = output.read_bytes()
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertEqual(output.read_bytes(), contents)
            command[-1] = str(ROOT / 'forbidden-log-score.json')
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            self.assertFalse(Path(command[-1]).exists())


if __name__ == '__main__':
    unittest.main()
