"""Numerical/contract checks for opt-in net flow, not migration validation."""
from copy import deepcopy
from dataclasses import replace
import hashlib
import json
import math
import unittest

from institutional_lab.empirical_demography import (
    DemographyConfig, DemographyProfile, NetInternationalMigration,
    annual_q_to_hazard, project_months,
)

SEXES = ('male', 'female')


def profile(n=0., age=20, sex='male', q=0., fertility=0.):
    counts = {s: [0.]*101 for s in SEXES}
    counts[sex][age] = n
    return DemographyProfile(counts, {s: [q]*100+[1.] for s in SEXES},
        {s: 2. for s in SEXES}, (0., 0., 0., fertility, 0., 0., 0., 0.))


def migration(annual=1200., age=20, sex='male'):
    weights = {s: [0.]*101 for s in SEXES}
    weights[sex][age] = 1.
    return NetInternationalMigration(annual, weights,
        'Synthetic one-age/source-sex allocation assumption for tests, not empirical evidence',
        {'source': 'synthetic analytical fixture', 'reference_period': 'one year'})


class EmpiricalMigrationTests(unittest.TestCase):
    def assert_balance(self, report, places=8):
        self.assertAlmostEqual(report['initial_population']+report['births']-report['deaths']
            +report['net_migration'], report['final_population'], places=places)
        self.assertAlmostEqual(report['stock_balance_residual'], 0., places=places)
        self.assertAlmostEqual(sum(sum(x) for x in report['net_migration_age_sex'].values()),
            report['net_migration'], places=places)
        for row in report['monthly_history']:
            self.assertAlmostEqual(row['population']-report['initial_population']
                -row['births_cumulative']+row['deaths_cumulative']-row['net_migration_cumulative'],
                row['stock_balance_residual'], places=places)

    def test_none_exact_recovered_baseline_report(self):
        # SHA256 from the independently imported immutable v20 recovery, not
        # from the new operator. No source files or absent monorepo are needed.
        p = profile(n=1000, age=25, sex='female', q=.2, fertility=.1)
        report = project_months(p)
        digest = hashlib.sha256(json.dumps(report, sort_keys=True,
            separators=(',', ':')).encode()).hexdigest()
        self.assertEqual(digest, '0f03ceb03bdcb515d95196253f0713efd13694e98addae8db39ca0615f04e488')
        self.assertEqual(report, project_months(p, migration=None))
        self.assertNotIn('migration', report)
        self.assertNotIn('net_migration', report)

    def test_zero_flow_preserves_all_numerical_outputs_exactly(self):
        for k in (12, 24, 48, 96):
            p = profile(1000, 25, 'female', .2, .1)
            config = DemographyConfig(steps_per_year=k)
            closed = project_months(p, 2, config)
            opened = project_months(p, 2, config, migration=migration(0.))
            for key in ('initial_population', 'final_population', 'births', 'deaths',
                    'stock_balance_residual', 'population_age_sex', 'person_years_age_sex',
                    'deaths_age_sex', 'births_by_reporting_age_bin'):
                self.assertEqual(closed[key], opened[key], key)
            for left, right in zip(closed['monthly_history'], opened['monthly_history']):
                self.assertEqual(left, {k: v for k, v in right.items() if k != 'net_migration_cumulative'})
            self.assertEqual(opened['net_migration'], 0.)
            self.assert_balance(opened)

    def test_zero_months_is_no_transition_even_with_nonzero_flow(self):
        report = project_months(profile(1000.), 0, migration=migration())
        self.assertEqual(report['final_population'], 1000.)
        self.assertEqual(report['net_migration'], 0.)
        self.assertEqual(report['monthly_history'], [])
        self.assertEqual(report['migration']['requested_net_migration'], 0.)
        self.assert_balance(report)

    def test_zero_hazard_analytical_stock_and_exposure(self):
        for k in (12, 24, 48, 96):
            report = project_months(profile(), config=DemographyConfig(steps_per_year=k),
                migration=migration())
            self.assertAlmostEqual(report['final_population'], 1200.)
            self.assertAlmostEqual(report['net_migration'], 1200.)
            self.assertAlmostEqual(sum(report['person_years_age_sex']['male']), 600.)
            self.assertAlmostEqual(report['population_age_sex']['male'][20], 600.)
            self.assertAlmostEqual(report['population_age_sex']['male'][21], 600.)
            self.assertEqual(report['births'], 0.)
            self.assertEqual(report['deaths'], 0.)
            self.assert_balance(report)

    def test_actual_age_exposure_converges_to_continuous_uniform_arrival_limit(self):
        errors = []
        for k in (12, 24, 48, 96):
            report = project_months(profile(), config=DemographyConfig(steps_per_year=k),
                migration=migration())
            # Integral over residence time and uniform arrival age gives M/3
            # exposure at age20 and M/6 at age21, not M/2 at the entry age.
            errors.append(abs(report['person_years_age_sex']['male'][20]-400.))
            self.assertGreater(report['person_years_age_sex']['male'][21], 200.)
        for coarse, fine in zip(errors, errors[1:]):
            self.assertAlmostEqual(fine/coarse, .25, places=8)

    def test_split_timing_analytic_constant_hazard_and_resolution(self):
        h = annual_q_to_hazard(.2)
        exact_continuous = 1200*(-math.expm1(-h))/h
        errors = []
        for k in (12, 24, 48, 96):
            report = project_months(profile(q=.2), config=DemographyConfig(steps_per_year=k),
                migration=migration())
            expected_split = 1200/k*(.5*math.exp(-h)+.5
                +sum(math.exp(-h*j/k) for j in range(1, k)))
            self.assertAlmostEqual(report['final_population'], expected_split, places=8)
            self.assertAlmostEqual(sum(report['person_years_age_sex']['male']),
                (1200-expected_split)/h, places=8)
            errors.append(abs(report['final_population']-exact_continuous))
            self.assert_balance(report)
        for coarse, fine in zip(errors, errors[1:]):
            self.assertLess(fine/coarse, .251)
            self.assertGreater(fine/coarse, .249)

    def test_arrivals_receive_only_actual_fertility_exposure(self):
        report = project_months(profile(fertility=.1), migration=migration(age=25, sex='female'))
        self.assertAlmostEqual(sum(report['person_years_age_sex']['female'][25:30]), 600.)
        self.assertAlmostEqual(report['births'], 60.)
        self.assertAlmostEqual(report['final_population'], 1260.)
        self.assert_balance(report)

    def test_newborn_deaths_remain_counted_once(self):
        report = project_months(profile(q=.2, fertility=.1), migration=migration(age=25, sex='female'))
        self.assertGreater(sum(report['deaths_age_sex'][s][0] for s in SEXES), 0.)
        self.assertAlmostEqual(sum(sum(x) for x in report['deaths_age_sex'].values()), report['deaths'])
        self.assert_balance(report)

    def test_fractional_horizon_scales_persons_per_year_not_probability(self):
        report = project_months(profile(), 3, migration=migration(1200.))
        self.assertAlmostEqual(report['net_migration'], 300.)
        self.assertAlmostEqual(report['final_population'], 300.)
        self.assertAlmostEqual(sum(report['person_years_age_sex']['male']), 37.5)
        self.assert_balance(report)

    def test_full_age_source_sex_allocation_is_applied_not_inferred(self):
        m = migration()
        weights = {s: [0.]*101 for s in SEXES}
        weights['male'][0] = .25
        weights['female'][100] = .75
        report = project_months(profile(), 1, migration=replace(m, age_sex_weights=weights))
        self.assertEqual(report['net_migration_age_sex']['male'][0], 25.)
        self.assertEqual(report['net_migration_age_sex']['female'][100], 75.)
        self.assertEqual(report['migration']['inputs']['age_sex_weights'], weights)
        self.assertEqual(report['migration']['inputs']['units'], 'persons/year')
        self.assertIn('not_empirically_verified', report['migration']['allocation_status'])
        self.assert_balance(report)

    def test_feasible_negative_flow_conserves_stock_without_clipping(self):
        report = project_months(profile(1000.), 1, migration=migration(-120.))
        self.assertAlmostEqual(report['final_population'], 990.)
        self.assertEqual(report['net_migration'], -10.)
        self.assertAlmostEqual(sum(report['person_years_age_sex']['male']), 995/12)
        self.assertTrue(all(v >= 0 for s in SEXES for v in report['population_age_sex'][s]))
        self.assert_balance(report)

    def test_negative_open_tail_analytical_split(self):
        report = project_months(profile(1000., age=100), 1, migration=migration(-120., age=100))
        expected = (1000-5)*math.exp(-.5/12)-5
        self.assertAlmostEqual(report['final_population'], expected)
        self.assertAlmostEqual(report['person_years_age_sex']['male'][100],
            (995-995*math.exp(-.5/12))/.5)
        self.assert_balance(report)

    def test_negative_flow_can_nearly_deplete_terminal_stock_without_clipping(self):
        # Round up the analytical initial stock, not the operator's available
        # mass. A one-ulp deficit must not be silently clipped away by runtime.
        n = math.nextafter(5.+5.*math.exp(.5/12), math.inf)
        report = project_months(profile(n, age=100), 1, migration=migration(-120., age=100))
        self.assertAlmostEqual(report['final_population'], 0., places=12)
        self.assert_balance(report)

    def test_negative_flow_rejects_infeasible_start_and_end(self):
        with self.assertRaisesRegex(ValueError, 'substep 1 start.*male age 20'):
            project_months(profile(), 1, migration=migration(-120.))
        # Start removal is possible, but aging empties some of the specified
        # stratum before the second removal. Stock in age21 must not rescue it.
        with self.assertRaisesRegex(ValueError, 'substep 1 end.*male age 20'):
            project_months(profile(100.), 1, migration=migration(-1200.))
        # Mass in a different source sex is equally unavailable.
        with self.assertRaisesRegex(ValueError, 'infeasible negative net migration'):
            project_months(profile(1000., sex='female'), 1, migration=migration(-120.))

    def test_invalid_annual_counts_and_migration_types(self):
        for value in (True, False, None, '1200', float('nan'), float('inf'), -float('inf'), 10**1000):
            with self.subTest(value=value), self.assertRaises(ValueError): migration(value)
        for value in (False, 0, {}, object()):
            with self.assertRaises(ValueError): project_months(profile(), migration=value)
        with self.assertRaisesRegex(ValueError, 'scenario net migration'):
            project_months(profile(), 1200, migration=migration(1e308))

    def test_invalid_missing_extra_or_malformed_strata(self):
        m = migration()
        for weights in (None, [], {'male': [1.]*101},
                {'male': [0.]*101, 'female': [0.]*101, 'unknown': [0.]*101},
                {'male': [0.]*100, 'female': [0.]*101},
                {'male': [0.]*102, 'female': [0.]*101},
                {'male': 'x'*101, 'female': [0.]*101}):
            with self.assertRaises(ValueError): replace(m, age_sex_weights=weights)

    def test_invalid_weights_and_nonunit_or_zero_sum(self):
        m = migration()
        for value in (True, False, None, '1', -.1, 1.1, float('nan'), float('inf'), 10**1000):
            weights = deepcopy(m.age_sex_weights)
            weights['male'][20] = value
            with self.subTest(value=value), self.assertRaises(ValueError):
                replace(m, age_sex_weights=weights)
        for value in (0., .99):
            weights = deepcopy(m.age_sex_weights)
            weights['male'][20] = value
            with self.assertRaisesRegex(ValueError, 'sum to one'):
                replace(m, age_sex_weights=weights)

    def test_near_unit_weights_are_never_silently_normalized(self):
        weights = deepcopy(migration().age_sex_weights)
        weights['male'][20] = 1.-5e-13
        report = project_months(profile(), 1, migration=replace(migration(), age_sex_weights=weights))
        self.assertEqual(report['migration']['inputs']['age_sex_weights'], weights)
        self.assertEqual(report['migration']['supplied_weight_sum'], 1.-5e-13)
        self.assertLess(report['net_migration'], 100.)
        self.assertEqual(report['migration']['requested_net_migration'], 100.)
        self.assertEqual(report['migration']['applied_minus_requested'], report['net_migration']-100.)
        self.assert_balance(report)

    def test_invalid_basis_and_provenance(self):
        m = migration()
        for basis in ('', ' ', None, True):
            with self.assertRaises(ValueError): replace(m, allocation_basis=basis)
        for provenance in ({}, None, {'source': 'x'}, {'source': True, 'reference_period': 'x'},
                {'source': 'x', 'reference_period': ' '},
                {'source': 'x', 'reference_period': 'x', 'invalid': float('nan')}):
            with self.assertRaises(ValueError): replace(m, provenance=provenance)

    def test_observation_window_distinct_from_projection_window(self):
        m = replace(migration(), provenance={'source': 'synthetic historical total',
            'reference_period': 'July2023 to July2024', 'observation_start_date': '2023-07-01',
            'observation_end_date': '2024-07-01'})
        report = project_months(profile(), migration=m)
        self.assertEqual(report['migration']['source_observation_interval'],
            {'start_date': '2023-07-01', 'end_date': '2024-07-01'})
        self.assertEqual(report['migration']['projection_interval'],
            {'start_date': '2024-07-01', 'end_date': '2025-07-01'})
        self.assertEqual(report['migration']['temporal_status'],
            'historical_migration_rate_reused_outside_observed_window')
        aligned = project_months(replace(profile(), year=2023), migration=m)
        self.assertIn('not_independent_validation', aligned['migration']['temporal_status'])

    def test_invalid_or_partial_observation_window(self):
        m = migration()
        for values in ({'observation_start_date': '2023-07-01'},
                {'observation_end_date': '2024-07-01'},
                {'observation_start_date': True, 'observation_end_date': '2024-07-01'},
                {'observation_start_date': '20230701', 'observation_end_date': '2024-07-01'},
                {'observation_start_date': '2024-07-01', 'observation_end_date': '2024-07-01'},
                {'observation_start_date': '2025-07-01', 'observation_end_date': '2024-07-01'}):
            with self.assertRaises(ValueError): replace(m, provenance={**m.provenance, **values})

    def test_inputs_and_exports_detached_and_mutation_rejected(self):
        original = migration()
        weights = deepcopy(original.age_sex_weights)
        provenance = deepcopy(original.provenance)
        m = replace(original, age_sex_weights=weights, provenance=provenance)
        weights['male'][20] = .5
        provenance['source'] = 'changed'
        self.assertEqual(m.age_sex_weights['male'][20], 1.)
        self.assertEqual(m.provenance, original.provenance)
        exported = m.to_dict()
        exported['age_sex_weights']['male'][20] = .5
        exported['provenance']['source'] = 'changed'
        report = project_months(profile(), 0, migration=m)
        report['migration']['inputs']['age_sex_weights']['male'][20] = .5
        self.assertEqual(m.age_sex_weights['male'][20], 1.)
        m.age_sex_weights['male'][20] = .5
        with self.assertRaisesRegex(ValueError, 'modified after validation'):
            project_months(profile(), migration=m)
        with self.assertRaises(ValueError): m.to_dict()

    def test_no_residual_or_domestic_flow_is_added(self):
        report = project_months(profile(), 1, migration=migration())
        self.assertEqual(report['net_migration'], 100.)
        self.assertIn('not included', report['migration']['census_residual'])
        self.assertIn('not gross foreign arrivals', ' '.join(report['limits']))
        self.assertIn('domestic moves', ' '.join(report['limits']))
        self.assertEqual(report['evidence']['observed'], [])


if __name__ == '__main__': unittest.main()
