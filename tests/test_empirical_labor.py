"""Numerical/accounting tests, not empirical or causal validation."""
import copy
import math
import unittest

from institutional_lab.empirical_labor import (
    CORE, IDENTITY, STATES, core_matrix, fit_transitions, source_accounting,
    step, validate_matrix,
)


def flows(matrix):
    return {a + b: matrix[i][j] for i, a in enumerate(STATES)
            for j, b in enumerate(STATES)}


class LaborTransitionsTests(unittest.TestCase):
    def setUp(self):
        self.matrix = ((.8, .1, .1), (.3, .4, .3), (.2, .1, .7))
        self.observed = flows(((80, 10, 10), (6, 8, 6), (10, 5, 35)))

    def test_state_and_cell_order(self):
        self.assertEqual(STATES, ('E', 'U', 'N'))
        self.assertEqual(CORE, ('EE', 'EU', 'EN', 'UE', 'UU', 'UN', 'NE', 'NU', 'NN'))
        self.assertEqual(core_matrix(self.observed), ((80., 10., 10.), (6., 8., 6.), (10., 5., 35.)))

    def test_one_month_transition_orientation(self):
        result = step((100, 20, 50), self.matrix)
        self.assertEqual(result['core_flows'], ((80., 10., 10.), (6., 8., 6.), (10., 5., 35.)))
        self.assertEqual(result['final'], (96., 23., 51.))
        self.assertEqual(result['accounting_residual'], 0.)
        self.assertEqual(result['net_scope'], 0.)

    def test_identity_leaves_closed_stock_unchanged(self):
        for stocks in ((0., 0., 0.), (1., 2., 3.), (1e-12, 0., 4.)):
            with self.subTest(stocks=stocks):
                self.assertEqual(step(stocks, IDENTITY)['final'], stocks)

    def test_permutation_orientation(self):
        matrix = ((0, 1, 0), (0, 0, 1), (1, 0, 0))
        self.assertEqual(step((7, 11, 13), matrix)['final'], (13., 7., 11.))

    def test_zero_stock_accepts_nonidentity_matrix(self):
        result = step((0, 0, 0), self.matrix)
        self.assertEqual(result['final'], (0., 0., 0.))
        self.assertEqual(result['accounting_residual'], 0.)

    def test_fit_recovers_single_month(self):
        fit = fit_transitions([self.observed])
        self.assertEqual(fit['matrix'], self.matrix)
        self.assertEqual(fit['origin_exposure_thousands'], (100., 20., 50.))
        self.assertEqual(fit['months'], 1)
        self.assertIn('conditional', fit['denominator'])

    def test_fit_is_exposure_weighted_not_average_probabilities(self):
        first = flows(((1, 0, 0), (0, 2, 0), (0, 0, 3)))
        second = flows(((0, 9, 0), (8, 0, 0), (7, 0, 0)))
        fit = fit_transitions([first, second])
        self.assertEqual(fit['matrix'], ((.1, .9, 0.), (.8, .2, 0.), (.7, 0., .3)))
        self.assertEqual(fit['origin_exposure_thousands'], (10., 10., 10.))
        self.assertNotEqual(fit['matrix'][0][0], .5)
        self.assertEqual(fit['months'], 2)

    def test_repeated_training_is_scale_invariant(self):
        expected = fit_transitions([self.observed])
        result = fit_transitions([self.observed] * 7)
        self.assertEqual(result['matrix'], expected['matrix'])
        self.assertEqual(result['origin_exposure_thousands'], tuple(7*x for x in expected['origin_exposure_thousands']))

    def test_fitting_accepts_ordered_tuple(self):
        self.assertEqual(fit_transitions((self.observed,)), fit_transitions([self.observed]))

    def test_fitting_rejects_unordered_or_nonsequence_input(self):
        for value in (None, {}, 'rows', 2, iter([self.observed])):
            with self.subTest(value_type=type(value).__name__), self.assertRaises(ValueError):
                fit_transitions(value)

    def test_month_with_zero_exposure_allowed_when_pool_positive(self):
        empty = flows(((0, 0, 0), (0, 0, 0), (0, 0, 0)))
        self.assertEqual(fit_transitions([empty, self.observed])['matrix'], self.matrix)

    def test_empty_fit_rejected(self):
        with self.assertRaises(ValueError):
            fit_transitions([])

    def test_zero_pooled_origin_rejected(self):
        for origin in STATES:
            row = dict(self.observed)
            for destination in STATES:
                row[origin + destination] = 0
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                fit_transitions([row])

    def test_missing_core_cells_rejected(self):
        for key in CORE:
            row = dict(self.observed)
            del row[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                core_matrix(row)

    def test_nonmapping_core_rejected(self):
        for row in (None, [], (), 'EE', 12):
            with self.subTest(row=row), self.assertRaises(ValueError):
                core_matrix(row)

    def test_core_numeric_rejections(self):
        for value in (True, False, None, '1', -1, math.nan, math.inf, -math.inf, 10**1000):
            row = dict(self.observed, EE=value)
            with self.subTest(value_type=type(value).__name__), self.assertRaises(ValueError):
                core_matrix(row)

    def test_core_extra_metadata_retained_but_not_treated_as_flow(self):
        row = dict(self.observed, month='2024-01', quality_note='synthetic')
        self.assertEqual(core_matrix(row), core_matrix(self.observed))

    def test_malformed_matrices_rejected(self):
        for matrix in (None, {}, (), IDENTITY[:2], (IDENTITY[0], IDENTITY[1], [0, 1]),
                       (IDENTITY[0], IDENTITY[1], [0, 0, 1, 0]),
                       (IDENTITY[0], IDENTITY[1], '001')):
            with self.subTest(matrix=matrix), self.assertRaises(ValueError):
                validate_matrix(matrix)

    def test_matrix_numeric_rejections(self):
        for value in (True, False, None, '1', -1, math.nan, math.inf, -math.inf, 10**1000):
            matrix = [list(row) for row in IDENTITY]
            matrix[0][0] = value
            with self.subTest(value_type=type(value).__name__), self.assertRaises(ValueError):
                validate_matrix(matrix)

    def test_matrix_rows_not_implicitly_normalized(self):
        for scale in (0., .5, 1.001, 2.):
            matrix = [[scale*x for x in row] for row in IDENTITY]
            with self.subTest(scale=scale), self.assertRaises(ValueError):
                validate_matrix(matrix)

    def test_row_not_column_stochastic_required(self):
        with self.assertRaises(ValueError):
            validate_matrix(((.8, .3, .2), (.1, .4, .1), (.1, .3, .7)))

    def test_list_matrix_converted_to_immutable_tuple(self):
        matrix = [list(row) for row in self.matrix]
        self.assertEqual(validate_matrix(matrix), self.matrix)
        self.assertIsInstance(validate_matrix(matrix), tuple)

    def test_invalid_stock_and_scope_shapes_rejected(self):
        for value in (None, '123', [], (1, 2), (1, 2, 3, 4), {'E': 1, 'U': 2, 'N': 3}):
            for argument in ('stocks', 'scope_in', 'scope_out'):
                with self.subTest(argument=argument, value=value), self.assertRaises(ValueError):
                    if argument == 'stocks':
                        step(value, IDENTITY)
                    else:
                        step((1, 2, 3), IDENTITY, **{argument: value})

    def test_invalid_numeric_stock_and_scope_values_rejected(self):
        for value in (True, False, None, '1', math.nan, math.inf, -math.inf, 10**1000):
            for argument in ('stocks', 'scope_in', 'scope_out'):
                with self.subTest(argument=argument, value_type=type(value).__name__), self.assertRaises(ValueError):
                    if argument == 'stocks':
                        step((value, 2, 3), IDENTITY)
                    else:
                        step((1, 2, 3), IDENTITY, **{argument: (value, 0, 0)})

    def test_negative_stock_rejected(self):
        with self.assertRaises(ValueError):
            step((-1, 2, 3), IDENTITY)

    def test_scope_out_is_subtracted_before_transition(self):
        result = step((100, 20, 50), self.matrix, scope_out=(10, 0, 0), scope_in=(0, 2, 0))
        self.assertEqual(result['continuing'], (90., 20., 50.))
        self.assertEqual(result['final'], (88., 24., 50.))
        self.assertEqual(result['net_scope'], -8.)
        self.assertEqual(result['accounting_residual'], 0.)

    def test_signed_scope_adjustments_allowed_and_ledger_separate(self):
        result = step((10, 20, 30), IDENTITY, scope_out=(-2, 3, 0), scope_in=(-1, 0, 4))
        self.assertEqual(result['continuing'], (12., 17., 30.))
        self.assertEqual(result['final'], (11., 17., 34.))
        self.assertEqual(result['scope_out'], (-2., 3., 0.))
        self.assertEqual(result['scope_in'], (-1., 0., 4.))
        self.assertEqual(result['net_scope'], 2.)
        self.assertEqual(result['accounting_residual'], 0.)

    def test_impossible_origin_outflow_not_clipped(self):
        with self.assertRaises(ValueError):
            step((10, 20, 30), IDENTITY, scope_out=(11, 0, 0))

    def test_impossible_negative_destination_not_clipped(self):
        with self.assertRaises(ValueError):
            step((10, 20, 30), IDENTITY, scope_in=(-11, 0, 0))

    def test_exactly_exhausted_origin_allowed(self):
        self.assertEqual(step((10, 20, 30), IDENTITY, scope_out=(10, 0, 0))['final'], (0., 20., 30.))

    def test_overflow_in_pooled_cells_rejected(self):
        row = flows(((1e308, 0, 0), (0, 1, 0), (0, 0, 1)))
        with self.assertRaises(ValueError):
            fit_transitions([row, row])

    def test_overflow_in_pooled_row_exposure_rejected(self):
        row = flows(((1e308, 1e308, 0), (0, 1, 0), (0, 0, 1)))
        with self.assertRaises(ValueError):
            fit_transitions([row])

    def test_overflow_in_stock_total_rejected(self):
        with self.assertRaises(ValueError):
            step((1e308, 1e308, 0), IDENTITY)

    def test_overflow_in_signed_scope_continuing_rejected(self):
        with self.assertRaises(ValueError):
            step((1e308, 0, 0), IDENTITY, scope_out=(-1e308, 0, 0))

    def test_many_closed_steps_conserve_population(self):
        stocks = (100000., 10000., 80000.)
        initial = math.fsum(stocks)
        for _ in range(120):
            result = step(stocks, self.matrix)
            stocks = result['final']
            self.assertAlmostEqual(math.fsum(stocks), initial, places=7)
            self.assertTrue(all(value >= 0 for value in stocks))

    def test_no_mutation_of_runtime_inputs(self):
        stocks = [100, 20, 50]
        matrix = [list(row) for row in self.matrix]
        incoming, outgoing = [1, 2, 3], [4, 5, 6]
        before = copy.deepcopy((stocks, matrix, incoming, outgoing, self.observed))
        step(stocks, matrix, scope_in=incoming, scope_out=outgoing)
        validate_matrix(matrix)
        fit_transitions([self.observed])
        self.assertEqual(before, (stocks, matrix, incoming, outgoing, self.observed))


class LaborSourceAccountingTests(unittest.TestCase):
    def setUp(self):
        self.previous = {'E': 101, 'U': 22, 'N': 53}
        self.current = flows(((80, 10, 10), (6, 8, 6), (10, 5, 35)))
        self.current.update(E=100, U=28, N=57, OE=4, OU=5, ON=6, EO=1, UO=2, NO=3)

    def test_exact_source_accounting(self):
        result = source_accounting(self.previous, self.current)
        self.assertEqual(result['origin_residual_thousands'], (0., 0., 0.))
        self.assertEqual(result['destination_residual_thousands'], (0., 0., 0.))

    def test_rounded_source_residuals_retained_with_sign(self):
        self.previous['U'] += 1
        self.current['E'] -= 1
        result = source_accounting(self.previous, self.current)
        self.assertEqual(result['origin_residual_thousands'], (0., -1., 0.))
        self.assertEqual(result['destination_residual_thousands'], (1., 0., 0.))

    def test_signed_scope_source_residuals(self):
        self.current['EO'] = -1
        self.current['OE'] = -4
        result = source_accounting(self.previous, self.current)
        self.assertEqual(result['origin_residual_thousands'], (-2., 0., 0.))
        self.assertEqual(result['destination_residual_thousands'], (-8., 0., 0.))

    def test_source_accounting_preserves_inputs(self):
        before = copy.deepcopy((self.previous, self.current))
        source_accounting(self.previous, self.current)
        self.assertEqual(before, (self.previous, self.current))

    def test_missing_previous_stock_schema_rejected(self):
        for key in STATES:
            previous = dict(self.previous)
            del previous[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                source_accounting(previous, self.current)

    def test_missing_current_stock_scope_schema_rejected(self):
        for key in tuple(STATES) + ('OE', 'OU', 'ON', 'EO', 'UO', 'NO'):
            current = dict(self.current)
            del current[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                source_accounting(self.previous, current)

    def test_nonmapping_accounting_schema_rejected(self):
        for value in (None, [], (), 'stocks', 1):
            with self.subTest(value=value, side='previous'), self.assertRaises(ValueError):
                source_accounting(value, self.current)
            with self.subTest(value=value, side='current'), self.assertRaises(ValueError):
                source_accounting(self.previous, value)

    def test_invalid_source_numbers_rejected(self):
        for key in ('E', 'OE', 'EO', 'EE'):
            for value in (True, None, '1', math.nan, math.inf, 10**1000):
                current = dict(self.current, **{key: value})
                with self.subTest(key=key, value_type=type(value).__name__), self.assertRaises(ValueError):
                    source_accounting(self.previous, current)


if __name__ == '__main__':
    unittest.main()
