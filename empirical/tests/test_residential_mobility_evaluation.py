"""Synthetic evaluator checks, not an empirical simulator validation."""
from copy import deepcopy
import unittest

from empirical.residential_mobility.evaluate import CONTRACT, evaluate
from empirical.residential_mobility.ingest import AGES, ROOT, extract, load_verified


def fixture():
    blobs = load_verified(ROOT)
    rows = extract(blobs['acsdt1y2024-b07001.dat'], blobs['B07001.json'])
    return dict(observation_contract=deepcopy(CONTRACT), benchmark_use='used_for_tuning',
                counts={age: {r['category']: r['estimate'] for r in rows
                              if r['age'] == age and r['category'] != 'total'} for age in AGES})


class MobilityEvaluationTests(unittest.TestCase):
    def test_copied_reference_is_zero_discrepancy_not_validation(self):
        data = fixture()
        before = deepcopy(data)
        out = evaluate(data)
        self.assertEqual(data, before)
        self.assertEqual(out['pooled_total_variation'], 0)
        self.assertEqual(out['acs_age_weighted_total_variation'], 0)
        self.assertFalse(out['scientific_validity_established'])
        self.assertFalse(out['held_out_validation_established'])
        self.assertEqual(len(out['by_age']), 15)

    def test_age_standardization_separates_age_composition(self):
        data = fixture()
        data['counts'][AGES[0]] = {k: 10*v for k, v in data['counts'][AGES[0]].items()}
        out = evaluate(data)
        self.assertGreater(out['pooled_total_variation'], 0)
        self.assertEqual(out['acs_age_weighted_total_variation'], 0)

    def test_known_change_and_metric_bounds(self):
        data = fixture()
        for age in AGES:
            n = sum(data['counts'][age].values())
            data['counts'][age] = {c: n if c == 'same_house' else 0 for c in data['counts'][age]}
        out = evaluate(data)
        expected = 1-out['pooled_acs_shares']['same_house']
        self.assertAlmostEqual(out['pooled_total_variation'], expected)
        self.assertAlmostEqual(out['acs_age_weighted_total_variation'], expected)
        self.assertTrue(all(0 <= r['total_variation'] <= 1 for r in out['by_age']))

    def test_rejects_events_and_incomplete_observation_contract(self):
        for key, value in [('residence_basis', 'site_change_events'), ('lookback_years', True),
                           ('coverage', 'households_only'), ('age_basis', 'abstract_ticks')]:
            data = fixture()
            data['observation_contract'][key] = value
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'contract'):
                evaluate(data)
        data = fixture()
        del data['observation_contract']['return_moves']
        with self.assertRaises(ValueError):
            evaluate(data)

    def test_rejects_missing_age_category_zero_negative_float_and_bool(self):
        for value in (-1, 0.5, True):
            data = fixture()
            data['counts'][AGES[0]]['same_house'] = value
            with self.assertRaises(ValueError):
                evaluate(data)
        for change in ('age', 'category', 'empty'):
            data = fixture()
            if change == 'age':
                del data['counts'][AGES[0]]
            elif change == 'category':
                del data['counts'][AGES[0]]['from_abroad']
            else:
                data['counts'][AGES[0]] = {c: 0 for c in data['counts'][AGES[0]]}
            with self.assertRaises(ValueError):
                evaluate(data)

    def test_no_tuning_declaration_still_not_verified_holdout(self):
        data = fixture()
        data['benchmark_use'] = 'not_used_for_tuning_declared'
        self.assertFalse(evaluate(data)['held_out_validation_established'])

    def test_rejects_extra_person_fields_and_unknown_tuning_role(self):
        data = fixture()
        data['person_ids'] = ['private-id']
        with self.assertRaises(ValueError):
            evaluate(data)
        data = fixture()
        data['benchmark_use'] = 'validated'
        with self.assertRaises(ValueError):
            evaluate(data)


if __name__ == '__main__':
    unittest.main()
