"""Exact joint-household software checks; not causal or predictive validation."""

from copy import deepcopy
import json
import math
from pathlib import Path
import tempfile
import unittest

from institutional_lab.empirical_household_joint import (
    HOUSEHOLD_TYPES, INCOME_EDGES_2024, JOINT_SCHEMA, load_household_joint,
    summarize_household_joint, validate_household_joint,
)


ROOT = Path(__file__).resolve().parents[1]


def source_fixture(empty=False):
    populated = {} if empty else {
        ('family', 2, 1): (2, 10), ('family', 8, 16): (1, 3),
        ('nonfamily', 1, 1): (1, 5), ('nonfamily', 10, 5): (1, 2),
    }
    rows = []
    for kind in HOUSEHOLD_TYPES:
        for size in range(1, 21):
            for income in range(1, 17):
                samples, households = populated.get((kind, size, income), (0, 0))
                rows.append(dict(household_type=kind, size=size, income_bin=income,
                                 b19001_cell='B19001_' + str(income + 1).zfill(3),
                                 income_lower_2024=INCOME_EDGES_2024[income - 1],
                                 income_upper_exclusive_2024=INCOME_EDGES_2024[income],
                                 sample_households=samples, households_wgtp=households,
                                 resident_slots_np_x_wgtp=size * households))
    return dict(schema_version=1, dataset='2024 ACS 1-year Public Use Microdata Sample housing file',
                geography='synthetic test population', by_type_size_income=rows,
                transform={'income': 'HINCP * ADJINC / 1000000', 'nested': [1]},
                source_url='synthetic fixture, no empirical source assertion')


def active_cell(source):
    return next(row for row in source['by_type_size_income'] if row['households_wgtp'])


class EmpiricalHouseholdJointTests(unittest.TestCase):
    def test_exact_joint_summary(self):
        profile = validate_household_joint(source_fixture())
        self.assertEqual(profile['schema'], JOINT_SCHEMA)
        self.assertEqual(len(profile['cells']), 640)
        state = summarize_household_joint(profile)
        self.assertEqual(state['source_totals']['households_wgtp'], 20)
        self.assertEqual(state['source_totals']['resident_slots_np_x_wgtp'], 69)
        self.assertEqual(state['source_totals']['mean_reported_np'], 69 / 20)
        self.assertEqual(state['seven_plus']['family']['mean_reported_np'], 8)
        self.assertEqual(state['seven_plus']['nonfamily']['mean_reported_np'], 10)
        self.assertEqual(state['diagnostics']['source_sample_households'], 5)
        self.assertEqual(state['by_type']['family']['households_wgtp'], 13)
        self.assertEqual(state['by_type']['family']['resident_slots_np_x_wgtp'], 44)
        self.assertEqual(state['by_income'][0]['households_wgtp'], 15)
        self.assertEqual(state['by_income'][-1]['households_wgtp'], 3)

    def test_full_np_income_joint_not_independence_synthesis(self):
        state = summarize_household_joint(source_fixture())
        active = [row for row in state['joint_cells'] if row['households_wgtp']]
        self.assertEqual(len(active), 4)
        self.assertEqual({(row['household_type'], row['size'], row['income_bin']) for row in active},
                         {('family', 2, 1), ('family', 8, 16), ('nonfamily', 1, 1), ('nonfamily', 10, 5)})
        self.assertEqual(sum(row['households_wgtp'] * row['size'] for row in active), 69)

    def test_household_scaling_preserves_joint_proportions_and_reported_np(self):
        state = summarize_household_joint(source_fixture(), scale_by_households=50)
        self.assertEqual(state['scaling']['factor'], 2.5)
        self.assertEqual(state['applied_totals']['households_wgtp'], 50)
        self.assertEqual(state['applied_totals']['resident_slots_np_x_wgtp'], 172.5)
        self.assertEqual(state['source_totals']['resident_slots_np_x_wgtp'], 69)
        self.assertEqual(state['seven_plus']['family']['mean_reported_np'], 8)
        self.assertEqual(state['seven_plus']['nonfamily']['mean_reported_np'], 10)
        for source, row in zip(source_fixture()['by_type_size_income'], state['joint_cells']):
            self.assertEqual(row['households_wgtp'], source['households_wgtp'] * 2.5)
            self.assertEqual(row['resident_slots_np_x_wgtp'], row['households_wgtp'] * row['size'])
            self.assertEqual(row['source_sample_households'], source['sample_households'])
        self.assertEqual(state['diagnostics']['household_count_target_residual'], 0)
        self.assertEqual(state['diagnostics']['slots_minus_households_times_mean_np'], 0)

    def test_resident_control_is_comparison_only_not_normalization(self):
        first = summarize_household_joint(source_fixture(), resident_person_control=80)
        second = summarize_household_joint(source_fixture(), resident_person_control=8000)
        self.assertEqual(first['joint_cells'], second['joint_cells'])
        self.assertEqual(first['applied_totals'], second['applied_totals'])
        self.assertEqual(first['comparison']['source_roster_slots_minus_resident_person_control'], -11)
        self.assertEqual(second['comparison']['source_roster_slots_minus_resident_person_control'], -7931)
        self.assertFalse(first['comparison']['weighting_estimands_equal'])
        self.assertIsNone(summarize_household_joint(source_fixture())['comparison']['resident_person_control'])

    def test_empty_source_and_zero_scaling(self):
        empty = summarize_household_joint(source_fixture(empty=True), scale_by_households=0)
        self.assertEqual(empty['applied_totals']['households_wgtp'], 0)
        self.assertEqual(empty['applied_totals']['resident_slots_np_x_wgtp'], 0)
        self.assertIsNone(empty['applied_totals']['mean_reported_np'])
        self.assertIsNone(empty['seven_plus']['family']['mean_reported_np'])
        with self.assertRaisesRegex(ValueError, 'empty household joint'):
            summarize_household_joint(source_fixture(empty=True), scale_by_households=1)
        zero = summarize_household_joint(source_fixture(), scale_by_households=0)
        self.assertEqual(zero['applied_totals']['households_wgtp'], 0)
        self.assertEqual(zero['applied_totals']['resident_slots_np_x_wgtp'], 0)
        self.assertEqual(zero['source_totals']['households_wgtp'], 20)
        self.assertEqual(zero['diagnostics']['source_sample_households'], 5)

    def test_income_edges_negative_first_bin_and_open_top_not_midpoints(self):
        state = summarize_household_joint(source_fixture())
        self.assertIsNone(state['by_income'][0]['income_lower_2024'])
        self.assertEqual(state['by_income'][0]['income_upper_exclusive_2024'], 10000)
        self.assertEqual(state['by_income'][-1]['income_lower_2024'], 200000)
        self.assertIsNone(state['by_income'][-1]['income_upper_exclusive_2024'])
        self.assertNotIn('mean_income', state)
        self.assertIn('Negative income stays in the first bin', ' '.join(state['limitations']))

    def test_order_independent_validation(self):
        source = source_fixture()
        source['by_type_size_income'].reverse()
        self.assertEqual(validate_household_joint(source), validate_household_joint(source_fixture()))

    def test_missing_duplicate_extra_and_incomplete_cells_rejected(self):
        source = source_fixture()
        source['by_type_size_income'].pop()
        with self.assertRaises(ValueError):
            validate_household_joint(source)
        source = source_fixture()
        source['by_type_size_income'][-1] = deepcopy(source['by_type_size_income'][0])
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            validate_household_joint(source)
        source = source_fixture()
        source['by_type_size_income'].append(deepcopy(source['by_type_size_income'][0]))
        with self.assertRaises(ValueError):
            validate_household_joint(source)
        for key in source_fixture()['by_type_size_income'][0]:
            source = source_fixture()
            del source['by_type_size_income'][0][key]
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_household_joint(source)

    def test_nonfinite_boolean_negative_fractional_source_counts_rejected(self):
        for key in ('sample_households', 'households_wgtp', 'resident_slots_np_x_wgtp'):
            for value in (True, False, None, -1, math.nan, math.inf, 1.5, '2', 10**400):
                source = source_fixture()
                active_cell(source)[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    validate_household_joint(source)

    def test_type_size_and_income_indices_strict(self):
        for key, values in (
            ('size', [True, 0, 21, 7., '7']),
            ('income_bin', [True, 0, 17, 1., '1']),
            ('household_type', [None, 'other', True]),
        ):
            for value in values:
                source = source_fixture()
                active_cell(source)[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    validate_household_joint(source)

    def test_slot_identity_and_sample_weight_consistency(self):
        for key, value in (('resident_slots_np_x_wgtp', 99), ('sample_households', 0),
                           ('sample_households', 11), ('households_wgtp', 0)):
            source = source_fixture()
            active_cell(source)[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                validate_household_joint(source)
        source = source_fixture()
        source['by_type_size_income'][0].update(sample_households=1, households_wgtp=1,
                                              resident_slots_np_x_wgtp=1)
        with self.assertRaisesRegex(ValueError, 'structural zero'):
            validate_household_joint(source)

    def test_income_bin_metadata_cannot_be_stale(self):
        for key, value in (('income_lower_2024', 0), ('income_upper_exclusive_2024', None),
                           ('income_upper_exclusive_2024', True), ('b19001_cell', 'B19001_001')):
            source = source_fixture()
            active_cell(source)[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                validate_household_joint(source)

    def test_source_metadata_and_year_schemas(self):
        for key, value in (('schema_version', True), ('schema_version', 2),
                           ('dataset', '2023 ACS'), ('geography', ''),
                           ('transform', {'bad': math.nan})):
            source = source_fixture()
            source[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                validate_household_joint(source)
        for key, value in (('schema', 'other'), ('year', True), ('year', 2023), ('provenance', None)):
            profile = validate_household_joint(source_fixture())
            profile[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                validate_household_joint(profile)

    def test_invalid_scaling_and_person_controls(self):
        for key in ('scale_by_households', 'resident_person_control'):
            for value in (True, False, -1, math.nan, math.inf, '20', 10**400):
                with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                    summarize_household_joint(source_fixture(), **{key: value})
        with self.assertRaises(ValueError):
            summarize_household_joint(source_fixture(), scale_by_households=1e308)

    def test_source_and_output_are_detached_and_roundtrip_stable(self):
        source = source_fixture()
        profile = validate_household_joint(source)
        source['transform']['nested'][0] = 8
        active_cell(source)['households_wgtp'] = 100
        self.assertEqual(profile['provenance']['transform']['nested'], [1])
        state = summarize_household_joint(profile)
        state['provenance']['transform']['nested'][0] = 9
        state['joint_cells'][0]['households_wgtp'] = 9
        self.assertEqual(profile['provenance']['transform']['nested'], [1])
        self.assertEqual(profile['cells'][0]['households_wgtp'], 0)
        restored = json.loads(json.dumps(profile, allow_nan=False))
        self.assertEqual(summarize_household_joint(restored), summarize_household_joint(profile))

    def test_no_causal_or_person_linkage_claim(self):
        state = summarize_household_joint(source_fixture())
        self.assertFalse(state['individual_households_generated'])
        self.assertFalse(state['person_weighted_joint_identified'])
        self.assertFalse(state['causal_household_dynamics_identified'])
        self.assertIn('genomic and institutional causal effects', state['parameter_registry']['unidentified'])
        self.assertIn('No confidence interval', ' '.join(state['limitations']))
        self.assertIn('no equality is forced', ' '.join(state['limitations']))

    def test_offline_loader(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'joint.json'
            for source in (source_fixture(), validate_household_joint(source_fixture())):
                path.write_text(json.dumps(source))
                self.assertEqual(load_household_joint(path), validate_household_joint(source_fixture()))
            for content in ('[1]', '{}', '{invalid}'):
                path.write_text(content)
                with self.subTest(content=content), self.assertRaises(ValueError):
                    load_household_joint(path)
            with self.assertRaises(ValueError):
                load_household_joint(path.parent / 'missing.json')

    def test_redundant_source_size_marginals_cannot_disagree(self):
        source = source_fixture()
        rows = source['by_type_size_income']
        source['by_size_and_type'] = [dict(household_type=kind, size=size,
            **{field: sum(row[field] for row in rows if row['household_type'] == kind and row['size'] == size)
               for field in ('sample_households', 'households_wgtp', 'resident_slots_np_x_wgtp')})
            for kind in HOUSEHOLD_TYPES for size in range(1, 21)]
        validate_household_joint(source)
        source['by_size_and_type'][1]['households_wgtp'] += 1
        with self.assertRaisesRegex(ValueError, 'source type/size marginal'):
            validate_household_joint(source)

    def test_national_retained_source_when_available(self):
        path = ROOT / 'empirical/v21/pums/acs2024_pums_household_size.json'
        if not path.exists():
            self.skipTest('retained PUMS source not materialized in this checkout')
        profile = load_household_joint(path)
        state = summarize_household_joint(profile, resident_person_control=331722429)
        self.assertEqual(state['source_totals']['households_wgtp'], 132737145)
        self.assertEqual(state['source_totals']['resident_slots_np_x_wgtp'], 325953443)
        self.assertEqual(state['comparison']['source_roster_slots_minus_resident_person_control'], -5768986)
        self.assertAlmostEqual(state['seven_plus']['family']['mean_reported_np'], 7.803909481718229)
        self.assertAlmostEqual(state['seven_plus']['nonfamily']['mean_reported_np'], 9.042188239003625)
        self.assertEqual(state['seven_plus']['family']['source_sample_households'], 17338)
        self.assertEqual(state['seven_plus']['nonfamily']['source_sample_households'], 284)
        scaled = summarize_household_joint(profile, scale_by_households=132737146,
                                           resident_person_control=331722429)
        self.assertAlmostEqual(scaled['applied_totals']['households_wgtp'], 132737146)
        self.assertLess(scaled['comparison']['applied_roster_slots_minus_resident_person_control'], -5768980)
        self.assertAlmostEqual(scaled['seven_plus']['family']['mean_reported_np'], 7.803909481718229)

    def test_retained_redundant_binned_joint_and_tail_summaries_rechecked(self):
        path = ROOT / 'empirical/v21/pums/acs2024_pums_household_size.json'
        if not path.exists():
            self.skipTest('retained PUMS source not materialized in this checkout')
        source = json.loads(path.read_text())
        source['by_type_sizebin_income'][0]['households_wgtp'] = 1
        with self.assertRaisesRegex(ValueError, 'source binned joint'):
            validate_household_joint(source)
        source = json.loads(path.read_text())
        source['summary']['family']['seven_plus']['mean_np_wgtp'] = 10.75668860900381
        with self.assertRaisesRegex(ValueError, 'source tail mean NP'):
            validate_household_joint(source)


if __name__ == '__main__':
    unittest.main()
