"""Household marginal reconstruction tests, not empirical model validation."""

from copy import deepcopy
import json
import math
from pathlib import Path
import tempfile
import unittest

from institutional_lab.empirical_households import (
    CALIBRATION_SCHEMA, HOUSEHOLD_TYPES, InfeasibleHouseholdMarginals,
    fit_household_marginals, load_household_marginals, synthesize_households,
)


def fixture():
    """Exact artificial masses: family tail 8.5, nonfamily tail 9."""
    return dict(
        household_counts_by_type_and_size={
            'family': [0, 3, 2, 1, 0, 0, 2], 'nonfamily': [5, 2, 0, 0, 0, 0, 1]},
        household_population_by_type={'family': 33, 'nonfamily': 18},
        household_population=51, group_quarters_population=9, population_total=60,
        household_totals_by_type={'family': 8, 'nonfamily': 8}, total_households=16,
        year=2024, geography='artificial test fixture',
        provenance={'kind': 'synthetic exact fixture', 'nested': {'items': [1]}},
    )


def national_fixture():
    """Exact 2024 ACS 1-year national cells, retained as transparent test inputs.

    B11016 E003:E008 family sizes 2..7+; E010:E016 nonfamily sizes 1..7+.
    B11001 E001/E002/E007 verify household count totals. B11002 E001/E002/E012
    are all household residents, family-household residents, nonfamily residents.
    B26001 E001 is group quarters; B01001 E001 is ACS total, NOT PEP total.
    This fixture verifies arithmetic; it does not authenticate agency data.
    """
    return dict(
        household_counts_by_type_and_size={
            'family': [0, 37464784, 19274903, 15881762, 7504167, 2921802, 1919121],
            'nonfamily': [38315363, 7891795, 972170, 402766, 115303, 39578, 33632]},
        household_population_by_type={'family': 271976359, 'nonfamily': 59746070},
        household_population=331722429, group_quarters_population=8388561,
        population_total=340110990,
        household_totals_by_type={'family': 84966539, 'nonfamily': 47770607},
        total_households=132737146, year=2024, geography='United States',
        provenance={'source': 'ACS 2024 1-year national detailed tables',
                    'tables': ['B11016', 'B11001', 'B11002', 'B26001', 'B01001']},
    )


def empty_fixture(group_quarters=0):
    data = fixture()
    data['household_counts_by_type_and_size'] = {kind: [0] * 7 for kind in HOUSEHOLD_TYPES}
    data['household_totals_by_type'] = {kind: 0 for kind in HOUSEHOLD_TYPES}
    data['household_population_by_type'] = {kind: 0 for kind in HOUSEHOLD_TYPES}
    data.update(household_population=0, total_households=0,
                group_quarters_population=group_quarters, population_total=group_quarters)
    return data


class EmpiricalHouseholdTests(unittest.TestCase):
    def assert_state_identities(self, state, expected_total):
        self.assertAlmostEqual(state['household_population'] + state['group_quarters_population'],
                               expected_total, delta=max(1e-9, math.ulp(float(expected_total)) * 8))
        for kind in HOUSEHOLD_TYPES:
            counts = state['expected_household_counts_by_type_and_size'][kind]
            residents = state['expected_resident_mass_by_type_and_size'][kind]
            self.assertTrue(all(math.isfinite(x) and x >= 0 for x in counts + residents))
            self.assertAlmostEqual(math.fsum(counts), state['household_totals_by_type'][kind])
            self.assertAlmostEqual(math.fsum(residents), state['household_population_by_type'][kind])
            mean = state['mean_effective_occupancy_by_type'][kind]
            reconstructed = 0 if mean is None else mean * state['household_totals_by_type'][kind]
            self.assertAlmostEqual(reconstructed, state['household_population_by_type'][kind],
                                   delta=max(1e-9, math.ulp(float(expected_total)) * 8))
        mean = state['mean_effective_occupancy']
        reconstructed = 0 if mean is None else mean * state['total_households']
        self.assertAlmostEqual(reconstructed, state['household_population'],
                               delta=max(1e-9, math.ulp(float(expected_total)) * 8))

    def test_exact_conditional_fit_and_residuals(self):
        fit = fit_household_marginals(fixture())
        self.assertEqual(fit['schema'], CALIBRATION_SCHEMA)
        self.assertEqual(fit['parameters']['effective_7plus_occupancy_for_mass_closure'],
                         {'family': 8.5, 'nonfamily': 9.})
        self.assertEqual(fit['diagnostics']['objective_value'], 0.)
        self.assertEqual(fit['diagnostics']['identified_conditional_coefficients'], 2)
        self.assertEqual(fit['diagnostics']['max_abs_constraint_residual'], 0.)
        self.assertEqual(fit['fitted_resident_mass_by_type_and_size']['family'], [0, 6, 6, 4, 0, 0, 17])
        self.assertFalse(fit['diagnostics']['physical_tail_mean_identification'])

    def test_no_reweighting_default_preserves_source(self):
        state = synthesize_households(fit_household_marginals(fixture()))
        self.assert_state_identities(state, 60)
        self.assertEqual(state['total_households'], 16)
        self.assertEqual(state['household_population'], 51)
        self.assertEqual(state['group_quarters_population'], 9)
        self.assertEqual(state['bridge']['scale_factor'], 1)
        self.assertFalse(state['bridge']['reweighting_requested'])
        self.assertEqual(state['mean_effective_occupancy'], 51 / 16)

    def test_ratio_reweights_all_masses_and_retains_source(self):
        fit = fit_household_marginals(fixture())
        state = synthesize_households(fit, 150, reweight=True)
        self.assert_state_identities(state, 150)
        self.assertEqual(state['bridge']['scale_factor'], 2.5)
        self.assertEqual(state['household_population'], 127.5)
        self.assertEqual(state['group_quarters_population'], 22.5)
        self.assertEqual(state['total_households'], 40)
        self.assertEqual(state['source_targets']['population_total'], 60)
        self.assertEqual(state['applied_targets']['population_total'], 150)
        for kind in HOUSEHOLD_TYPES:
            for source, applied in zip(fixture()['household_counts_by_type_and_size'][kind],
                                       state['expected_household_counts_by_type_and_size'][kind]):
                self.assertEqual(applied, source * 2.5)
        self.assertEqual(state['parameters'], fit['parameters'])

    def test_fractional_expected_counts_are_supported(self):
        state = synthesize_households(fit_household_marginals(fixture()), 1, reweight=True)
        self.assert_state_identities(state, 1)
        self.assertEqual(state['expected_household_counts_by_type_and_size']['family'][-1], 2 / 60)
        self.assertLess(state['total_households'], 1)

    def test_different_universe_requires_explicit_opt_in(self):
        fit = fit_household_marginals(fixture())
        with self.assertRaisesRegex(ValueError, 'explicit reweight=True'):
            synthesize_households(fit, 61)
        # No relative tolerance may silently erase the real two-person ACS/PEP gap.
        national = fit_household_marginals(national_fixture())
        with self.assertRaisesRegex(ValueError, 'explicit reweight=True'):
            synthesize_households(national, 340110988)

    def test_national_cells_fit_effective_not_physical_occupancies(self):
        fit = fit_household_marginals(national_fixture())
        parameters = fit['parameters']['effective_7plus_occupancy_for_mass_closure']
        self.assertAlmostEqual(parameters['family'], 10.75668860900381)
        self.assertAlmostEqual(parameters['nonfamily'], 9.085394862036155)
        self.assertEqual(fit['diagnostics']['by_type']['family']['closed_bin_population'], 251332972)
        self.assertEqual(fit['diagnostics']['by_type']['nonfamily']['closed_bin_population'], 59440510)
        self.assertLessEqual(fit['diagnostics']['max_abs_constraint_residual'], 1e-7)
        self.assert_state_identities(synthesize_households(fit), 340110990)
        self.assertIn('weights differ', ' '.join(fit['limitations']))

    def test_national_two_person_universe_gap_is_explicit(self):
        state = synthesize_households(fit_household_marginals(national_fixture()), 340110988, reweight=True)
        self.assert_state_identities(state, 340110988)
        self.assertEqual(state['source_targets']['population_total'], 340110990)
        self.assertEqual(state['bridge']['demographic_minus_source_population'], -2)
        self.assertEqual(state['bridge']['scale_factor'], 340110988 / 340110990)
        self.assertEqual(state['applied_targets']['household_population'], 331722429 * 340110988 / 340110990)
        self.assertEqual(state['bridge']['source_group_quarters_share'], 8388561 / 340110990)

    def test_repeated_projection_is_stateless_composition_not_events(self):
        fit = fit_household_marginals(fixture())
        initial = deepcopy(fit)
        states = [synthesize_households(fit, total, reweight=True) for total in (60, 90, 30, 60)]
        self.assertEqual(states[0], states[-1])
        self.assertEqual(initial, fit)
        self.assertTrue(all('no household transitions' in state['bridge']['mechanism'] for state in states))
        self.assertNotIn('formations', states[1])
        self.assertNotIn('dissolutions', states[1])

    def test_zero_source_and_target_do_not_invent_occupancy(self):
        fit = fit_household_marginals(empty_fixture())
        state = synthesize_households(fit, 0, reweight=True)
        self.assert_state_identities(state, 0)
        self.assertIsNone(state['mean_effective_occupancy'])
        self.assertIsNone(state['bridge']['source_group_quarters_share'])
        self.assertEqual(fit['parameters']['effective_7plus_occupancy_for_mass_closure'],
                         {'family': None, 'nonfamily': None})
        self.assertEqual(fit['diagnostics']['identified_conditional_coefficients'], 0)
        self.assertIn('ratio undefined', state['bridge']['policy'])

    def test_cannot_expand_empty_source(self):
        fit = fit_household_marginals(empty_fixture())
        with self.assertRaisesRegex(ValueError, 'empty source'):
            synthesize_households(fit, 1, reweight=True)

    def test_can_reweight_nonempty_source_to_zero(self):
        state = synthesize_households(fit_household_marginals(fixture()), 0, reweight=True)
        self.assert_state_identities(state, 0)
        self.assertIsNone(state['mean_effective_occupancy'])
        self.assertEqual(state['bridge']['scale_factor'], 0)
        self.assertEqual(state['parameters']['effective_7plus_occupancy_for_mass_closure']['family'], 8.5)

    def test_group_quarters_only_is_not_households(self):
        state = synthesize_households(fit_household_marginals(empty_fixture(10)), 25, reweight=True)
        self.assert_state_identities(state, 25)
        self.assertEqual(state['total_households'], 0)
        self.assertEqual(state['household_population'], 0)
        self.assertEqual(state['group_quarters_population'], 25)
        self.assertIsNone(state['mean_effective_occupancy'])

    def test_no_tail_count_exact_population_has_undefined_tail(self):
        data = empty_fixture()
        data['household_counts_by_type_and_size']['family'][1] = 4
        data['household_totals_by_type']['family'] = 4
        data['household_population_by_type']['family'] = 8
        data.update(total_households=4, household_population=8, population_total=8)
        fit = fit_household_marginals(data)
        self.assertIsNone(fit['parameters']['effective_7plus_occupancy_for_mass_closure']['family'])
        self.assert_state_identities(synthesize_households(fit), 8)

    def test_no_tail_with_nonzero_population_residual_is_infeasible(self):
        data = empty_fixture()
        data['household_population_by_type']['family'] = 1
        data.update(household_population=1, population_total=1)
        with self.assertRaises(InfeasibleHouseholdMarginals) as caught:
            fit_household_marginals(data)
        self.assertEqual(caught.exception.diagnostics['population_residual'], -1)
        self.assertEqual(caught.exception.diagnostics['seven_plus_households'], 0)
        self.assertIsNone(caught.exception.diagnostics['effective_7plus_occupancy_for_mass_closure'])

    def test_tiny_nonzero_population_cannot_hide_in_zero_households(self):
        data = empty_fixture()
        data['household_population_by_type']['family'] = 1e-200
        data.update(household_population=1e-200, population_total=1e-200)
        with self.assertRaises(InfeasibleHouseholdMarginals):
            fit_household_marginals(data)

    def test_tiny_positive_counts_cannot_hide_under_zero_household_totals(self):
        data = empty_fixture()
        data['household_counts_by_type_and_size']['family'][1] = 1e-200
        with self.assertRaises(InfeasibleHouseholdMarginals):
            fit_household_marginals(data)

    def test_below_seven_tail_residual_is_reported_and_rejected(self):
        data = fixture()
        data['household_population_by_type']['family'] = 29  # Closed 16 + tail 13 < 2*7.
        data.update(household_population=47, population_total=56)
        with self.assertRaises(InfeasibleHouseholdMarginals) as caught:
            fit_household_marginals(data)
        diagnostics = caught.exception.diagnostics
        self.assertEqual(diagnostics['minimum_population'], 30)
        self.assertEqual(diagnostics['effective_7plus_occupancy_for_mass_closure'], 7)
        self.assertEqual(diagnostics['population_residual'], 1)

    def test_boundary_seven_is_allowed_but_not_hardcoded(self):
        data = fixture()
        data['household_population_by_type']['family'] = 30
        data.update(household_population=48, population_total=57)
        fit = fit_household_marginals(data)
        self.assertEqual(fit['parameters']['effective_7plus_occupancy_for_mass_closure']['family'], 7)
        self.assertEqual(fit['parameters']['effective_7plus_occupancy_for_mass_closure']['nonfamily'], 9)

    def test_missing_inputs_fail_closed(self):
        for key in fixture():
            if key == 'provenance':
                continue
            data = fixture()
            del data[key]
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'missing'):
                fit_household_marginals(data)
        for data in (None, [], 'test', 3):
            with self.subTest(data=data), self.assertRaises(ValueError):
                fit_household_marginals(data)

    def test_nonfinite_negative_and_boolean_scalar_inputs_rejected(self):
        for key in ('household_population', 'group_quarters_population', 'population_total', 'total_households'):
            for value in (None, True, False, -1, math.inf, -math.inf, math.nan, '60', 10**400):
                data = fixture()
                data[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    fit_household_marginals(data)

    def test_nonfinite_negative_and_boolean_nested_inputs_rejected(self):
        for value in (None, True, False, -1, math.inf, math.nan, '3'):
            data = fixture()
            data['household_counts_by_type_and_size']['family'][1] = value
            with self.subTest(count=value), self.assertRaises(ValueError):
                fit_household_marginals(data)
            for key in ('household_population_by_type', 'household_totals_by_type'):
                data = fixture()
                data[key]['family'] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    fit_household_marginals(data)

    def test_strict_type_and_bin_schemas(self):
        for key in ('household_counts_by_type_and_size', 'household_population_by_type', 'household_totals_by_type'):
            for value in ({'family': 1}, {'family': 1, 'nonfamily': 1, 'other': 1}, None):
                data = fixture()
                data[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    fit_household_marginals(data)
        for value in ([0] * 6, [0] * 8, '0000000', {i: 0 for i in range(7)}):
            data = fixture()
            data['household_counts_by_type_and_size']['family'] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                fit_household_marginals(data)

    def test_one_person_family_is_structural_zero(self):
        data = fixture()
        data['household_counts_by_type_and_size']['family'][0] = 1
        with self.assertRaisesRegex(ValueError, 'structural zero'):
            fit_household_marginals(data)

    def test_supplied_bin_labels_cannot_reorder_counts(self):
        for key in ('size_labels', 'size_bin_labels'):
            data = fixture()
            data[key] = ['7+', '6', '5', '4', '3', '2', '1']
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'ordered'):
                fit_household_marginals(data)

    def test_household_count_and_population_marginal_consistency(self):
        for key in ('household_population', 'group_quarters_population', 'population_total', 'total_households'):
            data = fixture()
            data[key] += 1
            with self.subTest(key=key), self.assertRaises(InfeasibleHouseholdMarginals):
                fit_household_marginals(data)
        for key in ('household_totals_by_type', 'household_population_by_type'):
            data = fixture()
            data[key]['family'] += 1
            with self.subTest(key=key), self.assertRaises(InfeasibleHouseholdMarginals):
                fit_household_marginals(data)

    def test_family_members_cannot_replace_all_family_household_residents(self):
        data = national_fixture()
        # B11002 relatives only: excludes 7,790,674 nonrelatives in family households.
        data['household_population_by_type']['family'] = 195652296 + 19327933 + 49205456
        with self.assertRaisesRegex(InfeasibleHouseholdMarginals, 'household population by type'):
            fit_household_marginals(data)

    def test_metadata_validation_and_detachment(self):
        for key, value in (('year', True), ('year', 2024.), ('year', 0),
                           ('geography', ''), ('geography', None), ('provenance', []),
                           ('provenance', {'bad': math.nan})):
            data = fixture()
            data[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                fit_household_marginals(data)
        data = fixture()
        fit = fit_household_marginals(data)
        data['provenance']['nested']['items'][0] = 99
        data['household_counts_by_type_and_size']['family'][1] = 99
        self.assertEqual(fit['source_targets']['provenance']['nested']['items'], [1])
        self.assertEqual(fit['fitted_household_counts_by_type_and_size']['family'][1], 3)
        state = synthesize_households(fit)
        state['source_targets']['provenance']['nested']['items'][0] = 100
        state['parameters']['effective_7plus_occupancy_for_mass_closure']['family'] = 100
        self.assertEqual(fit['source_targets']['provenance']['nested']['items'], [1])
        self.assertEqual(fit['parameters']['effective_7plus_occupancy_for_mass_closure']['family'], 8.5)

    def test_runtime_rechecks_entire_fit_instead_of_trusting_metadata(self):
        for key in ('schema', 'source_targets', 'parameters', 'diagnostics',
                    'fitted_household_counts_by_type_and_size', 'limitations', 'parameter_registry'):
            fit = fit_household_marginals(fixture())
            del fit[key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                synthesize_households(fit)
        fit = fit_household_marginals(fixture())
        fit['parameters']['effective_7plus_occupancy_for_mass_closure']['family'] = 7
        with self.assertRaisesRegex(ValueError, 'differs from reconstruction'):
            synthesize_households(fit)
        fit = fit_household_marginals(fixture())
        fit['parameters']['effective_7plus_occupancy_for_mass_closure']['family'] = True
        with self.assertRaises(ValueError):
            synthesize_households(fit)

    def test_runtime_nonfinite_and_boolean_inputs_rejected(self):
        fit = fit_household_marginals(fixture())
        for value in (True, False, -1, math.inf, math.nan, '60'):
            with self.subTest(population=value), self.assertRaises(ValueError):
                synthesize_households(fit, value, reweight=True)
        for value in (1, 0, None, 'true'):
            with self.subTest(reweight=value), self.assertRaises(ValueError):
                synthesize_households(fit, reweight=value)

    def test_numeric_overflow_fails_instead_of_emitting_infinity(self):
        data = fixture()
        data['household_counts_by_type_and_size']['family'] = [0, 1e308, 1e308, 0, 0, 0, 0]
        with self.assertRaises(ValueError):
            fit_household_marginals(data)
        fit = fit_household_marginals(fixture())
        state = synthesize_households(fit, 1e308, reweight=True)
        self.assert_state_identities(state, 1e308)
        # A finite population alone is not an error; only nonrepresentable scale/masses fail.
        fit = fit_household_marginals(empty_fixture(1e-308))
        with self.assertRaises(ValueError):
            synthesize_households(fit, 1e308, reweight=True)

    def test_registry_and_scope_do_not_claim_causal_calibration(self):
        fit = fit_household_marginals(fixture())
        for result in (fit, synthesize_households(fit)):
            self.assertFalse(result['physical_household_reconstruction_supported'])
            self.assertFalse(result['joint_microstructure_identified'])
            self.assertEqual(result['empirical_joint_compatibility'], 'not_established')
            self.assertTrue(result['algebraic_mass_closure_feasible'])
        registry = {row['name']: row for row in fit['parameter_registry']['parameters']}
        self.assertEqual(registry['household_counts_by_type_and_size']['status'], 'anchored')
        self.assertEqual(registry['effective_7plus_occupancy_for_mass_closure.family']['status'], 'estimated')
        self.assertEqual(registry['demographic_ratio_reweighting']['status'], 'assumed')
        self.assertEqual(registry['household_formation_dissolution_genomic_institutional_causal_parameters']['status'],
                         'unidentified')
        self.assertEqual(registry['physical_7plus_means_and_microhousehold_joint_distribution']['status'], 'unidentified')
        warnings = ' '.join(fit['limitations'])
        self.assertIn('not empirically validated', warnings)
        self.assertIn('No empirical confidence intervals', warnings)
        self.assertIn('not observed physical tail means', warnings)

    def test_json_serialization_and_offline_loader(self):
        fit = fit_household_marginals(fixture())
        restored = json.loads(json.dumps(fit, allow_nan=False))
        self.assertEqual(synthesize_households(fit), synthesize_households(restored))
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'households.json'
            for source in (fixture(), {'calibration_targets': fixture(), 'other_metadata': 'unused'}):
                path.write_text(json.dumps(source))
                loaded = load_household_marginals(path)
                self.assertEqual(fit_household_marginals(loaded), fit)
            for content in ('[1]', '{invalid}', '{}'):
                path.write_text(content)
                with self.subTest(content=content), self.assertRaises(ValueError):
                    load_household_marginals(path)
            with self.assertRaises(ValueError):
                load_household_marginals(Path(directory) / 'missing.json')

    def test_retained_national_source_when_available(self):
        path = Path(__file__).resolve().parents[1] / 'empirical/v21/household_targets.json'
        if not path.exists():
            self.skipTest('retained household source not materialized in this checkout')
        fit = fit_household_marginals(load_household_marginals(path))
        expected = fit_household_marginals(national_fixture())
        self.assertEqual(fit['parameters'], expected['parameters'])
        self.assertEqual(fit['fitted_household_counts_by_type_and_size'],
                         expected['fitted_household_counts_by_type_and_size'])
        state = synthesize_households(fit, 340110988, reweight=True)
        self.assert_state_identities(state, 340110988)


if __name__ == '__main__':
    unittest.main()
