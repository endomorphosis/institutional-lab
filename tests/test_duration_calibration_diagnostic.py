import copy
import csv
from fractions import Fraction as F
import hashlib
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from empirical.v22.evaluate import ROOT
from empirical.v24.duration_calibration_diagnostic import (
    evaluate, main, mixture_compatibility, observational_equivalence_witness,
    propagate_compatible_mix,
)


REPOSITORY = ROOT.parent.parent
RETAINED = REPOSITORY / 'validation/duration_calibration_diagnostic/development.json'


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True,
                                    separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def raw_source():
    with (ROOT / 'sources/monthly.csv').open(newline='') as stream:
        rows = list(csv.DictReader(stream))
    # Independent fixed calendar, not imported TRAIN or production window fitter.
    months = [f'{year}-{month:02}' for year in (2022, 2023) for month in range(1, 13)]
    selected = [row for row in rows if row['month'] in months]
    if [row['month'] for row in selected] != months:
        raise AssertionError('raw source chronology differs')
    cells = {a+b: sum(F(row[a+b]) for row in selected) for a in 'EUN' for b in 'EUN'}
    exposures = [sum(cells[a+b] for b in 'EUN') for a in 'EUN']
    matrix = [[cells[a+b] / exposures[i] for b in 'EUN'] for i, a in enumerate('EUN')]
    return rows, selected, cells, exposures, matrix


class DurationCalibrationDiagnosticTests(unittest.TestCase):
    def test_raw_csv_target_chronology_residuals_and_weighting(self):
        rows, selected, cells, exposures, matrix = raw_source()
        result = evaluate(ROOT / 'sources/monthly.csv')
        fit = result['source_fit']
        self.assertEqual(fit['training_months'], [row['month'] for row in selected])
        self.assertEqual(fit['training_months'][0], '2022-01')
        self.assertEqual(fit['training_months'][-1], '2023-12')
        self.assertEqual(rows[0]['month'], '2021-12')
        self.assertEqual(len(selected), 24)
        self.assertEqual([[F(v) for v in row] for row in fit['matrix']], matrix)
        self.assertEqual({k: F(v) for k, v in fit['pooled_core_mass_thousands'].items()}, cells)
        self.assertEqual(list(map(F, fit['origin_exposure_thousands'])), exposures)
        self.assertEqual(exposures, [3825695, 144849, 2387804])
        self.assertEqual(fit['source_core_rows_sha256'], digest([
            {key: row[key] for key in ['month'] + list(cells)} for row in selected]))
        self.assertEqual(result['source_fit_sha256'], digest(fit))
        for label, odds in (('half_exit_odds', F(1, 2)), ('unchanged_exit_odds', F(1)),
                            ('double_exit_odds', F(2))):
            case = result['cases'][label]
            output = case['compatibility']
            self.assertEqual(F(case['age_two_exit_odds_multiplier']), odds)
            self.assertEqual(output['state_age_weights'], [['1/2', '1/2']] * 3)
            row_l1 = []
            all_residuals = []
            for i, state in enumerate('EUN'):
                # Independently multiply original stay weight by one, exit
                # weights by odds, then normalize. Do not call the tilt helper.
                unnormalized = [p * (1 if j == i else odds) for j, p in enumerate(matrix[i])]
                later = [p / sum(unnormalized) for p in unnormalized]
                implied = [(a+b) / 2 for a, b in zip(matrix[i], later)]
                residuals = [p-q for p, q in zip(implied, matrix[i])]
                actual = output['by_state'][state]
                self.assertEqual(list(map(F, actual['source_row'])), matrix[i])
                self.assertEqual(list(map(F, actual['implied_row'])), implied)
                self.assertEqual(list(map(F, output['implied_matrix'][i])), implied)
                self.assertEqual(list(map(F, output['age_matrices'][0][i])), matrix[i])
                self.assertEqual(list(map(F, output['age_matrices'][1][i])), later)
                self.assertEqual(list(map(F, actual['signed_residual'])), residuals)
                self.assertEqual(sum(residuals), 0)
                l1 = sum(map(abs, residuals))
                self.assertEqual(F(actual['l1']), l1)
                self.assertEqual(F(actual['total_variation']), l1 / 2)
                self.assertEqual(F(actual['mean_absolute_cell_residual']), l1 / 3)
                row_l1.append(l1)
                all_residuals.extend(residuals)
            self.assertEqual(F(output['maximum_absolute_cell_residual']), max(map(abs, all_residuals)))
            self.assertEqual(output['exactly_matches_target'], odds == 1)
            weights = [x / sum(exposures) for x in exposures]
            self.assertEqual(list(map(F, output['origin_exposure_weights'])), weights)
            for key, divisor in (('total_variation', 2), ('mean_absolute_cell_residual', 3)):
                self.assertEqual(F(output['equal_row_mean'][key]), sum(row_l1) / (3 * divisor))
                self.assertEqual(F(output['origin_exposure_weighted_mean'][key]),
                                 sum(w*l1 for w, l1 in zip(weights, row_l1)) / divisor)

    def test_witness_independent_complete_paths_and_exact_difference(self):
        _, _, _, _, matrix = raw_source()
        witness = evaluate(ROOT / 'sources/monthly.csv')['observational_equivalence']
        p, q = matrix[1][1], matrix[1][0]
        epsilon = min(p, q) / 2
        self.assertEqual(F(witness['epsilon']), epsilon)
        self.assertEqual(epsilon, F(13887, 96566))
        survival = {}
        for label, direction in (('A', 1), ('B', -1)):
            expected = [[row[:] for row in matrix] for _ in range(3)]
            for age, sign in ((0, direction), (1, -direction)):
                expected[age][1][0] -= sign * epsilon
                expected[age][1][1] += sign * epsilon
            case = witness['cases'][label]
            actual = [[[F(x) for x in row] for row in m]
                      for m in case['compatibility']['age_matrices']]
            self.assertEqual(actual, expected)
            for m in actual:
                for row in m:
                    self.assertEqual(sum(row), 1)
                    self.assertGreaterEqual(min(row), 0)
            first_distribution = [F(0)] * 3
            no_first_exit = F(0)
            endpoint_u = F(0)
            # Enumerate every two-step trajectory, including exits and returns;
            # first-exit survival counts only U,U,U, never return paths.
            for initial_age, weight in enumerate((F(1, 2), F(1, 2)), 1):
                for tail in product(range(3), repeat=2):
                    state, age, mass = 1, initial_age, weight
                    for destination in tail:
                        mass *= expected[age-1][state][destination]
                        age = age + 1 if destination == state else 1
                        state = destination
                    first_distribution[tail[0]] += mass
                    if tail == (1, 1):
                        no_first_exit += mass
                    if tail[-1] == 1:
                        endpoint_u += mass
            self.assertEqual(first_distribution, matrix[1])
            self.assertEqual(F(case['one_step_no_first_exit']), p)
            self.assertEqual(F(case['two_step_no_first_exit']), no_first_exit)
            self.assertGreater(endpoint_u, no_first_exit)
            self.assertTrue(case['compatibility']['exactly_matches_target'])
            self.assertEqual(case['compatibility']['maximum_absolute_cell_residual'], '0')
            survival[label] = no_first_exit
        self.assertEqual(survival['A'], F(3274223715, 18649984712))
        self.assertEqual(survival['B'], F(4531052763, 18649984712))
        self.assertEqual(survival['B'] - survival['A'], p * epsilon)
        self.assertEqual(F(witness['two_step_survival_B_minus_A']), p * epsilon)
        self.assertGreater(p * epsilon, 0)

    def test_dynamic_witness_enumerates_all_two_step_paths(self):
        _, _, _, exposures, matrix = raw_source()
        result = evaluate(ROOT / 'sources/monthly.csv')['observational_equivalence']
        initial = [x / sum(exposures) for x in exposures]
        second_by_case = {}
        for label in ('A', 'B'):
            case = result['cases'][label]
            dynamic = case['dynamic_mixture']
            schedules = [[[F(x) for x in row] for row in m]
                         for m in case['compatibility']['age_matrices']]
            joint = [[F(0)] * 3 for _ in range(3)]
            second = [F(0)] * 3
            for origin, age, first, last in product(range(3), range(2), range(3), range(3)):
                mass = initial[origin] * F(1, 2) * schedules[age][origin][first]
                next_age = age + 1 if first == origin else 0
                joint[first][next_age] += mass * schedules[next_age][first][last]
                second[last] += mass * schedules[next_age][first][last]
            self.assertEqual(joint, [[F(x) for x in row] for row in dynamic['next_state_age_joint']])
            self.assertEqual(second, list(map(F, dynamic['second_step_state_shares'])))
            next_shares = [sum(row) for row in joint]
            self.assertEqual(next_shares, list(map(F, dynamic['next_state_shares'])))
            for state in range(3):
                expected = [sum(joint[state][a] * schedules[a][state][d] for a in range(3)) /
                            next_shares[state] for d in range(3)]
                self.assertEqual(expected, list(map(F, dynamic['next_compatibility']['implied_matrix'][state])))
            first = [sum(initial[i] * matrix[i][j] for i in range(3)) for j in range(3)]
            repeated = [sum(first[i] * matrix[i][j] for i in range(3)) for j in range(3)]
            self.assertEqual(next_shares, first)
            self.assertEqual(repeated, list(map(F, dynamic['repeated_target_second_step_shares'])))
            self.assertEqual([a-b for a,b in zip(second, repeated)],
                             list(map(F, dynamic['second_step_share_residual'])))
            second_by_case[label] = second
        self.assertNotEqual(second_by_case['A'], second_by_case['B'])

    def test_dynamic_mix_stationary_rows_and_zero_state_boundary(self):
        m = ((F(1, 2), F(1, 4), F(1, 4)),) * 3
        inputs = (m, (m, m, m), ((1, 0, 0), (0, 1, 0), (F(1, 2), F(1, 2), 0)),
                  (F(1, 3),) * 3)
        before = copy.deepcopy(inputs)
        result = propagate_compatible_mix(*inputs)
        self.assertTrue(result['next_compatibility']['exactly_matches_target'])
        self.assertEqual(result['second_step_share_residual'], (0, 0, 0))
        self.assertEqual(inputs, before)
        # Valid bounded inputs can generate conditional rational weights whose
        # numerators or denominators exceed the input budget after propagation.
        primes = (2305843009213693951, 2305843009213693921, 2305843009213693907)
        wide = tuple((F(1, x), F(1, x), 1-F(2, x)) for x in primes)
        large = propagate_compatible_mix(wide, (wide,) * 3,
                                         ((F(1, 2), F(1, 2), 0),) * 3,
                                         (F(1, 3),) * 3)
        self.assertTrue(large['next_compatibility']['exactly_matches_target'])
        self.assertEqual(large['second_step_share_residual'], (0, 0, 0))
        identity = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
        with self.assertRaises(ValueError):
            propagate_compatible_mix(identity, (identity,) * 3, ((1, 0, 0),) * 3, (1, 0, 0))
        with self.assertRaises(ValueError):
            propagate_compatible_mix(m, (m,) * 3, ((0, 0, 1),) * 3, (F(1, 3),) * 3)
        with self.assertRaises(ValueError):
            propagate_compatible_mix(m, (m,) * 2, ((1, 0),) * 3, (F(1, 3),) * 3)

    def test_state_conditional_zero_weights_and_immutability(self):
        identity = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        cycle = [[0, 1, 0], [0, 0, 1], [1, 0, 0]]
        weights = [[1, 0], [0, 1], [F(1, 4), F(3, 4)]]
        schedules = [identity, cycle]
        exposures = [1, 0, 3]
        before = copy.deepcopy((identity, schedules, weights, exposures))
        result = mixture_compatibility(identity, schedules, weights, exposures)
        self.assertEqual(result['implied_matrix'], ((F(1), F(0), F(0)),
                                                   (F(0), F(0), F(1)),
                                                   (F(3, 4), F(0), F(1, 4))))
        self.assertEqual(result['origin_exposure_weights'], (F(1, 4), F(0), F(3, 4)))
        self.assertEqual((identity, schedules, weights, exposures), before)
        single = mixture_compatibility(identity, [identity], [[1]] * 3)
        self.assertTrue(single['exactly_matches_target'])
        self.assertNotIn('origin_exposure_weighted_mean', single)
        maximum = mixture_compatibility(identity, [identity] * 12, [[1]+[0]*11] * 3)
        self.assertTrue(maximum['exactly_matches_target'])
        # A trailing zero age does not change results, yet its supplied matrix
        # is still checked, so invalid rows cannot hide behind zero weights.
        with self.assertRaises(ValueError):
            mixture_compatibility(identity, [identity, [[1, 1, 0]] * 3], [[1, 0]] * 3)

    def test_input_validation_and_witness_boundary(self):
        m = ((F(1, 2), F(1, 4), F(1, 4)),) * 3
        for weights in (None, [], [[1, 0]]*2, [[1]]*3, [[0, 0]]*3,
                        [[1, 1]]*3, [[-1, 2]]*3, [[True, 0]]*3,
                        [[0.5, 0.5]]*3, [['1/2', '1/2']]*3,
                        [[F(1, 2**129), 1-F(1, 2**129)]]*3):
            with self.subTest(weights=weights), self.assertRaises(ValueError):
                mixture_compatibility(m, (m, m), weights)
        for matrices in (None, [], [m]*13, [m[:2]], [[(1, 1, 0)]*3],
                         [[(True, 0, 0)]*3], [[(.5, .5, 0)]*3]):
            with self.subTest(matrices=matrices), self.assertRaises(ValueError):
                mixture_compatibility(m, matrices, [[1]]*3)
        for exposure in ([], [1, 2], [0, 0, 0], [-1, 1, 1], [True, 1, 1],
                         [1.0, 1, 1], ['1', 1, 1], [2**129, 1, 1]):
            with self.subTest(exposure=exposure), self.assertRaises(ValueError):
                mixture_compatibility(m, [m], [[1]]*3, exposure)
        with self.assertRaises(ValueError):
            mixture_compatibility([(1, 1, 0)]*3, [m], [[1]]*3)
        with self.assertRaises(ValueError):
            observational_equivalence_witness(((1, 0, 0), (0, 1, 0), (0, 0, 1)))

    def test_no_post_2023_or_stock_dependence_and_calendar_rejection(self):
        rows, _, _, _, _ = raw_source()
        baseline = evaluate(ROOT / 'sources/monthly.csv')
        changed = copy.deepcopy(rows)
        for row in changed:
            for state in 'EUN':
                row[state] = str(F(row[state]) + 500)
            if row['month'] == '2021-12' or row['month'] > '2023-12':
                for a in 'EUN':
                    for b in 'EUN':
                        row[a+b] = str(F(row[a+b]) + 123)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'changed.csv'
            def write(values):
                with path.open('w', newline='') as stream:
                    writer = csv.DictWriter(stream, list(rows[0]))
                    writer.writeheader()
                    writer.writerows(values)
            write(changed)
            self.assertEqual(evaluate(path), baseline)
            # fit_window retains the whole-file schema/calendar guard; it does
            # not silently sort or repair a damaged input file.
            for bad in (changed[:-1], changed[:2]+changed[3:],
                        [changed[0], changed[2], changed[1]]+changed[3:]):
                write(bad)
                with self.assertRaises(ValueError):
                    evaluate(path)

    def test_retained_report_cli_hashes_protected_paths_and_no_overwrite(self):
        saved = json.loads(RETAINED.read_text())
        expected = evaluate(ROOT / 'sources/monthly.csv')
        for key in expected:
            self.assertEqual(saved[key], expected[key])
        source_paths = [ROOT / 'manifest.json'] + [ROOT / p for p in saved['source_verification']['labor']['files']]
        before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths}
        self.assertEqual(saved['labor_csv_sha256'], before[str(ROOT / 'sources/monthly.csv')])
        self.assertEqual(saved['source_verification']['labor'], json.loads((ROOT / 'manifest.json').read_text()))
        self.assertFalse(saved['source_verification']['external_source_authentication'])
        for name, item in saved['source_verification']['labor']['files'].items():
            self.assertEqual(before[str(ROOT / name)], item['sha256'])
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            output = tmp / 'new' / 'report.json'
            command = [sys.executable, '-m', 'empirical.v24.duration_calibration_diagnostic', '--output']
            def run(path):
                return subprocess.run(command + [str(path)], cwd=REPOSITORY, capture_output=True, text=True)
            first = run(output)
            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(output.read_bytes(), RETAINED.read_bytes())
            original = output.read_bytes()
            self.assertNotEqual(run(output).returncode, 0)
            self.assertEqual(output.read_bytes(), original)
            output.write_text('existing user report\n')
            self.assertNotEqual(run(output).returncode, 0)
            self.assertEqual(output.read_text(), 'existing user report\n')
            for tree in (REPOSITORY / 'empirical', REPOSITORY / 'history'):
                blocked = tree / 'duration-calibration-must-not-create.json'
                self.assertFalse(blocked.exists())
                rejected = run(blocked)
                self.assertNotEqual(rejected.returncode, 0)
                self.assertIn('outside empirical input and historical trees', rejected.stderr)
                self.assertFalse(blocked.exists())
                link = tmp / tree.name
                link.symlink_to(tree, target_is_directory=True)
                self.assertNotEqual(run(link / blocked.name).returncode, 0)
                self.assertFalse(blocked.exists())
            blocked_parent = tmp / 'not-a-directory'
            blocked_parent.write_text('keep')
            self.assertNotEqual(run(blocked_parent / 'report.json').returncode, 0)
            self.assertEqual(blocked_parent.read_text(), 'keep')
            # Source verification failure must stop before report creation.
            rejected_path = tmp / 'no-report.json'
            with patch('sys.argv', command[2:] + [str(rejected_path)]), patch(
                    'empirical.v24.duration_calibration_diagnostic.verify_sources',
                    side_effect=ValueError('Source hash mismatch: fixture')):
                with self.assertRaises(SystemExit) as stopped:
                    main()
                self.assertEqual(stopped.exception.code, 2)
            self.assertFalse(rejected_path.exists())
        after = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths}
        self.assertEqual(before, after)


if __name__ == '__main__':
    unittest.main()
