import copy
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.v22.evaluate import ROOT
from empirical.v24.blend_residual_diagnostic import COMPONENTS, STATES, _matrix, evaluate, summarize
from empirical.v24.online_blend_brier import BASELINES, METHODS, evaluate as matched_evaluate
from empirical.v24.rolling_share_forecast import evaluate as forecast_evaluate
from institutional_lab.empirical_exit_game import _hash, _jsonable


def synthetic(observations, predictions):
    """Independent minimal upstream reports with directly summed one-hot loss."""
    origins, endpoints, matched_endpoints = [], [], []
    for t, actual in enumerate(observations):
        pair = dict(origin_month=f'2000-{t + 1:02}', target_month=f'2000-{t + 2:02}')
        matrices = {m: predictions[m][t] for m in METHODS}
        origins.append(dict(origin_month=pair['origin_month'],
                            matrices={m: matrices[m] for m in BASELINES}))
        endpoints.append(pair)
        models = {}
        for m in METHODS:
            by_state = {}
            for i, state in enumerate(STATES):
                p, q = matrices[m][i], actual[i]
                expected = sum(q[j] * sum((p[k] - int(j == k)) ** 2 for k in range(3))
                               for j in range(3))
                observed = 1 - sum(v * v for v in q)
                by_state[state] = dict(expected_brier=expected,
                                       observed_distribution_term=observed,
                                       excess_brier=expected - observed)
            models[m] = dict(by_state=by_state)
        matched_endpoints.append(dict(**pair, observed_transition_rows=actual, models=models,
                                      online_blend_prediction=dict(transition_matrix=matrices['online_blend'],
                                                                   lagged_weight=F(0))))
    forecasts = _jsonable(dict(states=STATES, origins=origins,
                               by_horizon={'1': dict(endpoints=endpoints)}))
    means = {m: dict(excess_brier=sum(e['models'][m]['by_state'][s]['excess_brier']
                                     for e in matched_endpoints for s in STATES) /
                                     (3 * len(matched_endpoints))) for m in METHODS}
    matched = _jsonable(dict(methods=METHODS, forecast_report_hash=_hash(forecasts),
                            endpoint_count=len(matched_endpoints), endpoints=matched_endpoints,
                            summary=dict(equal_row_mean=means)))
    return matched, forecasts


class BlendResidualTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.matched = matched_evaluate(ROOT / 'sources/monthly.csv')
        cls.forecasts = forecast_evaluate(ROOT / 'sources/monthly.csv')
        cls.result = summarize(cls.matched, cls.forecasts)

    def test_raw_csv_reconstruction_and_exact_components(self):
        with (ROOT / 'sources/monthly.csv').open(newline='') as stream:
            raw = list(csv.DictReader(stream))
        positions = {r['month']: i for i, r in enumerate(raw)}

        def fit(rows):
            mass = [[sum(F(r[s + d]) for r in rows) for d in STATES] for s in STATES]
            return [[v / sum(row) for v in row] for row in mass]

        predicted = {m: [] for m in METHODS}
        observed = []
        matched_index = {(e['origin_month'], e['target_month']): e for e in self.matched['endpoints']}
        for endpoint in self.result['endpoints']:
            pair = endpoint['origin_month'], endpoint['target_month']
            origin_position = positions[pair[0]]
            self.assertEqual(positions[pair[1]], origin_position + 1)
            pooled, lagged = fit(raw[1:origin_position + 1]), fit([raw[origin_position]])
            actual = fit([raw[positions[pair[1]]]])
            weight = F(matched_index[pair]['online_blend_prediction']['lagged_weight'])
            matrices = dict(expanding_pooled=pooled, lagged=lagged,
                            persistence=[[F(i == j) for j in range(3)] for i in range(3)],
                            online_blend=[[weight * lagged[i][j] + (1 - weight) * pooled[i][j]
                                           for j in range(3)] for i in range(3)])
            observed.append(actual)
            for method in METHODS:
                predicted[method].append(matrices[method])
                residuals = [[matrices[method][i][j] - actual[i][j] for j in range(3)] for i in range(3)]
                self.assertEqual([[F(v) for v in row] for row in endpoint['signed_residuals'][method]], residuals)
                self.assertTrue(all(sum(row) == 0 for row in residuals))
        n = len(observed)
        self.assertEqual(n, 24)
        for i, state in enumerate(STATES):
            for method in METHODS:
                model = self.result['by_origin'][state]['models'][method]
                for j, destination in enumerate(STATES):
                    p = [r[i][j] for r in predicted[method]]
                    q = [r[i][j] for r in observed]
                    residuals = [a - b for a, b in zip(p, q)]
                    mean = sum(residuals) / n
                    cell = model['by_destination'][destination]
                    self.assertEqual(F(cell['mean_prediction']), sum(p) / n)
                    self.assertEqual(F(cell['mean_observation']), sum(q) / n)
                    self.assertEqual(F(cell['mean_signed_residual']), mean)
                    self.assertEqual(F(cell['squared_mean_residual']), mean ** 2)
                    self.assertEqual(F(cell['mean_centered_squared_residual']), sum((v - mean) ** 2 for v in residuals) / n)
                    self.assertEqual(F(cell['mean_squared_residual']), sum(v * v for v in residuals) / n)
                    self.assertEqual((cell['positive_months'], cell['zero_months'], cell['negative_months']),
                                     (sum(v > 0 for v in residuals), sum(v == 0 for v in residuals), sum(v < 0 for v in residuals)))
                for component in COMPONENTS:
                    self.assertEqual(F(model['row_totals'][component]),
                                     sum(F(c[component]) for c in model['by_destination'].values()))

    def test_all_paired_destination_and_row_differences(self):
        for state, origin in self.result['by_origin'].items():
            for baseline, comparison in origin['online_blend_minus_baselines'].items():
                for component in COMPONENTS:
                    direct = sum(F(c[component]) for c in comparison['by_destination'].values())
                    self.assertEqual(F(comparison['row_totals'][component]), direct)
                    for destination in STATES:
                        self.assertEqual(F(comparison['by_destination'][destination][component]),
                                         F(origin['models']['online_blend']['by_destination'][destination][component]) -
                                         F(origin['models'][baseline]['by_destination'][destination][component]))
                row = comparison['row_totals']
                self.assertEqual(F(row['mean_squared_residual']),
                                 F(row['squared_mean_residual']) + F(row['mean_centered_squared_residual']))
        for method in METHODS:
            for component in COMPONENTS:
                self.assertEqual(F(self.result['equal_row_mean_components'][method][component]),
                                 sum(F(self.result['by_origin'][s]['models'][method]['row_totals'][component])
                                     for s in STATES) / 3)

    def test_synthetic_opposite_errors_cancel_but_mse_remains(self):
        observed = [[F(1, 2), F(1, 4), F(1, 4)]] * 3
        high = [[F(3, 4), F(0), F(1, 4)]] * 3
        low = [[F(1, 4), F(1, 2), F(1, 4)]] * 3
        matched, forecasts = synthetic([observed, observed], {m: [high, low] for m in METHODS})
        result = summarize(matched, forecasts)
        model = result['by_origin']['E']['models']['online_blend']
        self.assertEqual(F(model['by_destination']['E']['mean_signed_residual']), 0)
        self.assertEqual(F(model['row_totals']['squared_mean_residual']), 0)
        self.assertEqual(F(model['row_totals']['mean_squared_residual']), F(1, 8))
        self.assertEqual(F(model['row_totals']['mean_centered_squared_residual']), F(1, 8))
        self.assertEqual(model['by_destination']['E']['positive_months'], 1)
        self.assertEqual(model['by_destination']['E']['negative_months'], 1)

    def test_synthetic_constant_bias_and_single_month(self):
        observed = [[F(1, 2), F(1, 4), F(1, 4)]] * 3
        biased = [[F(3, 4), F(0), F(1, 4)]] * 3
        for n in (1, 3):
            predictions = {m: [observed] * n for m in METHODS}
            predictions['online_blend'] = [biased] * n
            predictions['expanding_pooled'] = [biased] * n
            result = summarize(*synthetic([observed] * n, predictions))
            origin = result['by_origin']['U']
            row = origin['models']['online_blend']['row_totals']
            self.assertEqual(F(row['squared_mean_residual']), F(1, 8))
            self.assertEqual(F(row['mean_centered_squared_residual']), 0)
            cells = origin['models']['online_blend']['by_destination']
            self.assertEqual(sum(F(c['mean_signed_residual']) for c in cells.values()), 0)
            self.assertEqual(F(cells['E']['mean_signed_residual']), F(1, 4))
            self.assertEqual(F(cells['U']['mean_signed_residual']), -F(1, 4))
            self.assertEqual(F(origin['online_blend_minus_baselines']['lagged']['row_totals']['mean_squared_residual']), F(1, 8))

    def test_nonmutation_order_and_provenance(self):
        before_matched, before_forecasts = copy.deepcopy(self.matched), copy.deepcopy(self.forecasts)
        result = summarize(self.matched, self.forecasts)
        self.assertEqual(self.matched, before_matched)
        self.assertEqual(self.forecasts, before_forecasts)
        self.assertEqual(result['matched_report_hash'], _hash(self.matched))
        self.assertEqual(result['forecast_report_hash'], _hash(self.forecasts))
        before_matched['endpoints'].reverse()
        before_forecasts['origins'].reverse()
        before_forecasts['by_horizon']['1']['endpoints'].reverse()
        before_matched['forecast_report_hash'] = _hash(before_forecasts)
        reordered = summarize(before_matched, before_forecasts)
        for key in ('by_origin', 'endpoints', 'equal_row_mean_components'):
            self.assertEqual(reordered[key], result[key])

    def test_bad_inputs_and_join_reconciliation_guards(self):
        cases = ('provenance', 'empty', 'duplicate', 'same_origin', 'same_target',
                 'missing_forecast_endpoint', 'changed_target', 'duplicate_origin_matrix',
                 'missing_origin_matrix', 'wrong_states', 'wrong_methods', 'count',
                 'short_matrix', 'negative_row', 'unnormalized', 'changed_matrix',
                 'changed_observation', 'bad_brier', 'bad_summary', 'forecast_tampering')
        for kind in cases:
            matched, forecasts = copy.deepcopy(self.matched), copy.deepcopy(self.forecasts)
            if kind == 'provenance': matched['forecast_report_hash'] = 'not-the-hash'
            elif kind == 'empty': matched['endpoints'] = []
            elif kind == 'duplicate': matched['endpoints'].append(copy.deepcopy(matched['endpoints'][0]))
            elif kind == 'same_origin': matched['endpoints'][1]['origin_month'] = matched['endpoints'][0]['origin_month']
            elif kind == 'same_target': matched['endpoints'][1]['target_month'] = matched['endpoints'][0]['target_month']
            elif kind == 'missing_forecast_endpoint': forecasts['by_horizon']['1']['endpoints'].pop()
            elif kind == 'changed_target': forecasts['by_horizon']['1']['endpoints'][0]['target_month'] = '2099-01'
            elif kind == 'duplicate_origin_matrix': forecasts['origins'].append(copy.deepcopy(forecasts['origins'][0]))
            elif kind == 'missing_origin_matrix': forecasts['origins'].pop()
            elif kind == 'wrong_states': forecasts['states'] = ['U', 'E', 'N']
            elif kind == 'wrong_methods': matched['methods'] = list(reversed(METHODS))
            elif kind == 'count': matched['endpoint_count'] += 1
            elif kind == 'short_matrix': forecasts['origins'][0]['matrices']['lagged'] = [[1, 0, 0]]
            elif kind == 'negative_row': forecasts['origins'][0]['matrices']['lagged'][0] = [2, -1, 0]
            elif kind == 'unnormalized': forecasts['origins'][0]['matrices']['lagged'][0] = [1, 1, 0]
            elif kind == 'changed_matrix': forecasts['origins'][0]['matrices']['lagged'][0] = [1, 0, 0]
            elif kind == 'changed_observation': matched['endpoints'][0]['observed_transition_rows'][0] = [1, 0, 0]
            elif kind == 'bad_brier': matched['endpoints'][0]['models']['online_blend']['by_state']['U']['expected_brier'] = '0'
            elif kind == 'bad_summary': matched['summary']['equal_row_mean']['lagged']['excess_brier'] = '100'
            elif kind == 'forecast_tampering': forecasts['origins'][0]['matrices']['lagged'][0] = [1, 0, 0]
            # Rehash intentional fixture changes so deeper guards are exercised.
            if kind not in ('provenance', 'forecast_tampering'):
                matched['forecast_report_hash'] = _hash(forecasts)
            with self.subTest(kind=kind), self.assertRaises(ValueError):
                summarize(matched, forecasts)

    def test_exact_matrix_input_types_shapes_and_bounds(self):
        identity = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        self.assertEqual(_matrix(identity), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
        for bad_value in (True, False, 1.0, None, '1.0', 'NaN', '1/0',
                          '1' * 80, str(2 ** 128), F(1, 2 ** 128)):
            bad = copy.deepcopy(identity)
            bad[0][0] = bad_value
            with self.subTest(value=repr(bad_value)), self.assertRaises(ValueError):
                _matrix(bad)
        for bad in ([], identity[:2], [identity[0], identity[1], '001'],
                    [[1, 0], identity[1], identity[2]]):
            with self.subTest(matrix=bad), self.assertRaises(ValueError):
                _matrix(bad)

    def test_frozen_weight_and_score_preserving_matrix_mutation(self):
        for weight in (-1, 2, True, 0.5, '1/3', '1/0', '1' * 80):
            changed = copy.deepcopy(self.matched)
            changed['endpoints'][0]['online_blend_prediction']['lagged_weight'] = weight
            with self.subTest(weight=weight), self.assertRaises(ValueError):
                summarize(changed, self.forecasts)
        changed = copy.deepcopy(self.matched)
        endpoint = changed['endpoints'][0]
        q = list(map(F, endpoint['observed_transition_rows'][0]))
        p = list(map(F, endpoint['online_blend_prediction']['transition_matrix'][0]))
        reflected = [2 * actual - predicted for predicted, actual in zip(p, q)]
        self.assertNotEqual(reflected, p)
        self.assertEqual(sum(reflected), 1)
        self.assertGreaterEqual(min(reflected), 0)
        self.assertEqual(sum((a - b) ** 2 for a, b in zip(reflected, q)),
                         sum((a - b) ** 2 for a, b in zip(p, q)))
        endpoint['online_blend_prediction']['transition_matrix'][0] = list(map(str, reflected))
        with self.assertRaisesRegex(ValueError, 'frozen blend weight'):
            summarize(changed, self.forecasts)

    def test_retained_report_cli_and_guards(self):
        retained = json.loads((ROOT.parents[1] / 'validation/blend_residual/development.json').read_text())
        bare = copy.deepcopy(retained)
        del bare['source_verification'], bare['labor_csv_sha256']
        self.assertEqual(bare, self.result)
        self.assertEqual(evaluate(ROOT / 'sources/monthly.csv'), self.result)
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / 'report.json'
            cmd = [sys.executable, '-m', 'empirical.v24.blend_residual_diagnostic', '--output', str(output)]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertEqual(json.loads(output.read_text()), retained)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            guarded = ROOT / 'sources' / 'forbidden-residual-test.json'
            self.assertNotEqual(subprocess.run(cmd[:-1] + [str(guarded)], capture_output=True).returncode, 0)
            self.assertFalse(guarded.exists())


if __name__ == '__main__':
    unittest.main()
