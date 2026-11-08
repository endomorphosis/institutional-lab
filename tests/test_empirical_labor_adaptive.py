"""Recency weighting tests; synthetic masses are not independent survey trials."""
from copy import deepcopy
import math
import unittest

from institutional_lab.empirical_labor import CORE, step
from institutional_lab.empirical_labor_adaptive import fit_adaptive


def row(month, diagonal=3., other=1.):
    return dict(month=month, **{key: diagonal if key[0] == key[1] else other for key in CORE})


class AdaptiveLaborTests(unittest.TestCase):
    def test_analytic_pooled_mass_weighting(self):
        rows = [row('2023-11', 6, 0), row('2023-12', 0, 3)]
        before = deepcopy(rows)
        fit = fit_adaptive(rows, forecast_month='2024-01', half_life_months=1)
        self.assertEqual(fit['weights'], (.5, 1.))
        self.assertEqual(fit['matrix'], ((1/3, 1/3, 1/3),)*3)
        self.assertEqual(fit['origin_exposure_weighted_thousands'], (9.,)*3)
        self.assertEqual(rows, before)

    def test_calendar_boundary_and_small_half_life(self):
        fit = fit_adaptive([row('2023-12'), row('2024-01', 8)],
                           forecast_month='2024-02', half_life_months=1e-320)
        self.assertEqual(fit['weights'], (0., 1.))
        self.assertEqual(fit['matrix'][0], (.8, .1, .1))

    def test_bad_parameters(self):
        for value in (True, False, 0, -1, float('nan'), float('inf'), '12', None, 10**500):
            with self.subTest(value=value), self.assertRaises(ValueError):
                fit_adaptive([row('2023-12')], forecast_month='2024-01', half_life_months=value)
        for value in ('2024-1', '2024-13', '0000-01', '2024-00', None, 202401):
            with self.subTest(value=value), self.assertRaises(ValueError):
                fit_adaptive([row('2023-12')], forecast_month=value)

    def test_bad_chronology_and_future(self):
        for dates in ([], ['2023-11'], ['2023-10','2023-12'],
                      ['2023-12','2023-12'], ['2023-12','2023-11'],
                      ['2024-01'], ['2024-02']):
            with self.subTest(dates=dates), self.assertRaises(ValueError):
                fit_adaptive([row(d) for d in dates], forecast_month='2024-01')

    def test_bad_exposures_and_overflow(self):
        for value in (0, -1, True, float('nan'), 1e308):
            bad = row('2023-12', value, value)
            with self.subTest(value=value), self.assertRaises(ValueError):
                fit_adaptive([bad], forecast_month='2024-01')
        bad = row('2023-12')
        del bad['EE']
        with self.assertRaises(ValueError):
            fit_adaptive([bad], forecast_month='2024-01')

    def test_accounting(self):
        matrix = fit_adaptive([row('2023-12')], forecast_month='2024-01')['matrix']
        ledger = step((100, 20, 40), matrix, scope_in=(2, -1, 3), scope_out=(1, 2, -1))
        self.assertAlmostEqual(sum(ledger['final']), 162)
        self.assertAlmostEqual(ledger['accounting_residual'], 0)
        for probabilities in matrix:
            self.assertAlmostEqual(sum(probabilities), 1)
            self.assertTrue(all(math.isfinite(v) and v >= 0 for v in probabilities))
