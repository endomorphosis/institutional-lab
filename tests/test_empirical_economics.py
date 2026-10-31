import copy
import json
import math
import unittest
from pathlib import Path

from institutional_lab.empirical_economics import (
    INCOME_EDGES_USD, PARAMETER_BOUNDS, PARAMETER_KEYS,
    calibrated_economic_snapshot, employment_rates, evaluate_income_checks,
    expected_income_bin_counts, fit_household_income, income_bin_probabilities,
    validate_income_parameters,
)


ROOT = Path(__file__).resolve().parents[1]


class EmpiricalEconomicsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = json.loads((ROOT / 'empirical/v21/economic_targets.json').read_text())
        cls.income = cls.source['income']
        cls.employment = cls.source['employment']
        cls.fit = fit_household_income(cls.income)

    def synthetic_income(self, median, sigma, total=1000000.):
        parameters = dict(log_median_usd=math.log(median), log_standard_deviation=sigma)
        income = copy.deepcopy(self.income)
        income['total_households'] = total
        for row, probability in zip(income['bins'], income_bin_probabilities(parameters)):
            row['count'] = total * probability
        return income, parameters

    def test_fit_is_deterministic_converged_and_preserves_inputs(self):
        before = copy.deepcopy(self.income)
        self.assertEqual(self.fit, fit_household_income(self.income))
        self.assertEqual(before, self.income)
        diagnostics = self.fit['diagnostics']
        self.assertTrue(diagnostics['converged'])
        self.assertLess(diagnostics['final_objective'], diagnostics['initial_objective'])
        self.assertLess(diagnostics['projected_gradient_norm'], 1e-8)
        self.assertEqual(diagnostics['active_bounds'], [])
        self.assertEqual(len(self.fit['bins']), 16)
        self.assertEqual(self.fit['excluded_cross_check_variables'], ['B19013_001E', 'B19083_001E'])

    def test_synthetic_recovery_across_interior_cases(self):
        for median, sigma in ((65000., .9), (120000., 1.3), (25000., .45), (180000., 1.7)):
            with self.subTest(median=median, sigma=sigma):
                income, expected = self.synthetic_income(median, sigma)
                fit = fit_household_income(income)
                self.assertTrue(fit['diagnostics']['converged'])
                self.assertLess(fit['diagnostics']['final_objective'], 1e-17)
                for key in PARAMETER_KEYS:
                    self.assertAlmostEqual(fit['parameters'][key], expected[key], places=7)

    def test_observation_operator_matches_independent_cdf_and_conserves_mass(self):
        parameters = dict(log_median_usd=math.log(75000.), log_standard_deviation=.8)
        probabilities = income_bin_probabilities(parameters)
        def cdf(x):
            return (1. + math.erf(math.log(x / 75000.) / (.8 * math.sqrt(2.)))) / 2.
        cdfs = [0.] + [cdf(edge) for edge in INCOME_EDGES_USD[1:-1]] + [1.]
        for i, probability in enumerate(probabilities):
            self.assertAlmostEqual(probability, cdfs[i + 1] - cdfs[i], places=15)
            self.assertGreaterEqual(probability, 0.)
        self.assertAlmostEqual(math.fsum(probabilities), 1., places=15)
        # Extreme modeling bounds still produce proper probabilities, not NaN.
        for mu in PARAMETER_BOUNDS[0]:
            for sigma in PARAMETER_BOUNDS[1]:
                p = income_bin_probabilities(dict(log_median_usd=mu, log_standard_deviation=sigma))
                self.assertAlmostEqual(math.fsum(p), 1., places=14)
                self.assertTrue(all(0 <= v <= 1 and math.isfinite(v) for v in p))

    def test_exact_proportion_least_squares_objective(self):
        rows = self.fit['bins']
        manual = math.fsum((r['fitted_share'] - r['count'] / self.fit['total_households']) ** 2 for r in rows) / 16.
        self.assertEqual(manual, self.fit['diagnostics']['final_objective'])
        self.assertAlmostEqual(math.sqrt(manual), self.fit['diagnostics']['rmse_bin_share'])
        scaled = copy.deepcopy(self.income)
        scaled['total_households'] *= 10
        for row in scaled['bins']:
            row['count'] *= 10
        other = fit_household_income(scaled)
        self.assertEqual(self.fit['parameters'], other['parameters'])
        self.assertEqual(self.fit['diagnostics'], other['diagnostics'])

    def test_withheld_statistics_and_survey_moes_cannot_change_fit(self):
        changed = copy.deepcopy(self.income)
        changed['validation']['median_income_usd'] = 999999.
        changed['validation']['gini'] = .99
        for row in changed['bins']:
            row['moe90'] = 'not a likelihood weight'
        self.assertEqual(self.fit, fit_household_income(changed))
        checks = evaluate_income_checks(self.fit, changed['validation'])
        self.assertLess(checks['median']['relative_difference'], -.9)
        self.assertLess(checks['gini']['signed_difference'], -.5)
        # Even structurally unreadable validation cannot enter the fit.
        changed['validation'] = object()
        self.assertEqual(self.fit, fit_household_income(changed))
        del changed['validation']
        self.assertEqual(self.fit, fit_household_income(changed))

    def test_unfavorable_cross_statistic_discrepancies_are_retained(self):
        before = copy.deepcopy(self.fit)
        checks = evaluate_income_checks(self.fit, self.income['validation'])
        self.assertEqual(self.fit, before)
        self.assertEqual(checks['median']['observed'], 81604.)
        self.assertEqual(checks['gini']['observed'], .4809)
        self.assertLess(checks['median']['relative_difference'], -.04)
        self.assertGreater(checks['median']['relative_difference'], -.06)
        self.assertLess(checks['gini']['signed_difference'], 0.)
        self.assertIn('not independent', checks['assessment'])
        self.assertIn('no refitting', checks['fitting_exclusion'])
        self.assertGreater(self.fit['diagnostics']['rmse_bin_share'], .01)
        self.assertEqual(checks['median']['model_implied'], math.exp(self.fit['parameters']['log_median_usd']))
        self.assertEqual(checks['gini']['model_implied'], math.erf(self.fit['parameters']['log_standard_deviation'] / 2.))

    def test_invalid_training_metadata_and_counts_fail_closed(self):
        changes = [('year', 2025), ('year', True), ('currency', 'food'), ('dollar_year', 2023),
                   ('dollar_year', 2024.), ('universe', 'people'), ('total_households', True),
                   ('total_households', 0), ('total_households', float('nan')),
                   ('total_households', float('inf')), ('total_households', 100), ('bins', []),
                   ('bins', self.income['bins'][:-1]), ('bins', list(reversed(self.income['bins'])))]
        for field, value in changes:
            with self.subTest(field=field, value=value):
                bad = copy.deepcopy(self.income); bad[field] = value
                with self.assertRaises(ValueError):
                    fit_household_income(bad)
        for value in (True, -1, float('nan'), float('inf'), 10 ** 1000, None, '100'):
            bad = copy.deepcopy(self.income); bad['bins'][0]['count'] = value
            with self.subTest(count=value), self.assertRaises(ValueError):
                fit_household_income(bad)
        overflowing = copy.deepcopy(self.income)
        overflowing['total_households'] = 1e308
        for row in overflowing['bins']:
            row['count'] = 1e308
        with self.assertRaises(ValueError):
            fit_household_income(overflowing)
        for index, field, value in ((0, 'lower_usd', 0), (0, 'upper_usd', True),
                                     (1, 'lower_usd', 9999), (15, 'upper_usd', 300000),
                                     (3, 'variable', 'B19001_002E')):
            bad = copy.deepcopy(self.income); bad['bins'][index][field] = value
            with self.subTest(index=index, field=field), self.assertRaises(ValueError):
                fit_household_income(bad)

    def test_invalid_parameters_and_validation_fail_closed(self):
        for key, (lo, hi) in zip(PARAMETER_KEYS, PARAMETER_BOUNDS):
            for value in (lo - .01, hi + .01, True, float('nan'), float('inf'), '1'):
                p = copy.deepcopy(self.fit['parameters']); p[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    validate_income_parameters(p)
        with self.assertRaises(ValueError):
            validate_income_parameters({})
        for field, value in (('year', 2025), ('median_income_usd', 0), ('median_income_usd', True),
                             ('median_income_usd', float('nan')), ('gini', -1), ('gini', 1.01),
                             ('gini', float('inf')), ('gini', '0.5')):
            validation = copy.deepcopy(self.income['validation']); validation[field] = value
            with self.subTest(field=field, value=value), self.assertRaises(ValueError):
                evaluate_income_checks(self.fit, validation)

    def test_expected_household_counts_default_to_observed_marginals(self):
        for total in (0, 10, 12345.678):
            scaled = expected_income_bin_counts(self.fit, total)
            self.assertEqual(scaled['basis'], 'observed')
            self.assertAlmostEqual(math.fsum(r['expected_households'] for r in scaled['bins']), total, places=10)
            self.assertEqual(scaled['bins'][0]['expected_households'], total * self.income['bins'][0]['count'] / self.income['total_households'])
            self.assertIn('assumes independence', scaled['joint_distribution'])
            self.assertIn('no category midpoint', scaled['within_bin_income'])
        fitted = expected_income_bin_counts(self.fit, 100., basis='fitted')
        self.assertNotEqual(fitted['bins'][0]['share'], self.fit['bins'][0]['observed_share'])
        for total in (-1, True, float('nan'), float('inf')):
            with self.assertRaises(ValueError):
                expected_income_bin_counts(self.fit, total)
        with self.assertRaises(ValueError):
            expected_income_bin_counts(self.fit, 100, basis='means')
        unconverged = copy.deepcopy(self.fit); unconverged['diagnostics']['converged'] = False
        with self.assertRaises(ValueError):
            expected_income_bin_counts(unconverged, 100, basis='fitted')

    def test_corrupted_fit_rejected_by_checks_and_scaling(self):
        cases = []
        for field, value in (('schema', 'other'), ('year', 2025), ('bins', []), ('parameters', {})):
            bad = copy.deepcopy(self.fit); bad[field] = value; cases.append(bad)
        for field, value in (('observed_share', .99), ('fitted_share', .99), ('count', 0), ('observed_share', True)):
            bad = copy.deepcopy(self.fit); bad['bins'][0][field] = value; cases.append(bad)
        for bad in cases:
            with self.assertRaises(ValueError):
                evaluate_income_checks(bad, self.income['validation'])
            with self.assertRaises(ValueError):
                expected_income_bin_counts(bad, 100.)

    def test_employment_uses_correct_civilian_and_labor_force_denominators(self):
        result = employment_rates(self.employment)
        counts, rates = result['counts'], result['rates']
        self.assertEqual(counts['civilian_population_16_plus'], 276249478 - 1272572)
        self.assertEqual(rates['civilian_labor_force_participation'], 175408841 / 274976906)
        self.assertEqual(rates['civilian_employment_population'], 167292666 / 274976906)
        self.assertEqual(rates['civilian_unemployment'], 8116175 / 175408841)
        self.assertNotEqual(rates['civilian_unemployment'], 8116175 / 176681413)
        self.assertAlmostEqual(sum(rates[k] for k in ('civilian_employment_population', 'civilian_unemployed_population', 'civilian_not_in_labor_force_population')), 1.)
        self.assertEqual(result['denominators']['civilian_unemployment'], 'civilian_labor_force')
        self.assertIn('Children under 16', ' '.join(result['limitations']))
        self.assertIn('not asserted equivalent to BLS', ' '.join(result['limitations']))

    def test_invalid_employment_data_fail_closed(self):
        for field, value in (('year', 2023), ('universe', 'everyone'), ('estimates', {})):
            bad = copy.deepcopy(self.employment); bad[field] = value
            with self.assertRaises(ValueError):
                employment_rates(bad)
        for variable in self.employment['estimates']:
            for value in (True, -1, float('nan'), float('inf'), 0, '1'):
                bad = copy.deepcopy(self.employment); bad['estimates'][variable] = value
                with self.subTest(variable=variable, value=value), self.assertRaises(ValueError):
                    employment_rates(bad)
        zero = copy.deepcopy(self.employment)
        zero['estimates'] = {k: 0 for k in zero['estimates']}
        with self.assertRaises(ValueError):
            employment_rates(zero)

    def test_snapshot_is_json_serializable_unmutating_and_explicitly_marginal(self):
        before = copy.deepcopy(self.source)
        snapshot = calibrated_economic_snapshot(self.income, self.employment, expected_households=1000.5)
        self.assertEqual(before, self.source)
        self.assertEqual(json.loads(json.dumps(snapshot, allow_nan=False)), snapshot)
        self.assertEqual(snapshot['income_calibration'], self.fit)
        self.assertEqual(snapshot['expected_income_counts']['basis'], 'observed')
        self.assertIn('not an integrated causal economy', snapshot['scope'])
        limitations = ' '.join(snapshot['limitations'])
        for phrase in ('not whole-society', 'negative/loss', 'not identified', 'no 95%', 'synthetic food', 'assumes independence'):
            self.assertIn(phrase, limitations)
        self.assertNotIn('mean_income_usd', snapshot)
        without_validation = copy.deepcopy(self.income); without_validation.pop('validation')
        lean = calibrated_economic_snapshot(without_validation, self.employment)
        self.assertNotIn('income_cross_statistic_checks', lean)
        self.assertNotIn('expected_income_counts', lean)


if __name__ == '__main__':
    unittest.main()
