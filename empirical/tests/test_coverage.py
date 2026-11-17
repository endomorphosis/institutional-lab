"""Observed-support tests use artificial labels/years, never historical evidence."""
import unittest
from empirical.analyze import coverage, summarize, NUMERIC


def row(country, year, institution='A', value=None):
    return dict(country=country, year=year, institution=institution,
                **{field: value for field in NUMERIC})


class CoverageTests(unittest.TestCase):
    def test_compact_inclusive_gaps_and_no_extrapolation(self):
        report = coverage([row('Test', 9999), row('Test', 1), row('Test', 4)])
        self.assertEqual(report['by_country']['Test'], {
            'first_observed_year': 1, 'last_observed_year': 9999,
            'observed_year_count': 3, 'interior_unobserved_year_count': 9996,
            'interior_unobserved_year_ranges': [
                {'first_year': 2, 'last_year': 3, 'count': 2},
                {'first_year': 5, 'last_year': 9998, 'count': 9994}]})

    def test_singletons_and_contiguous_years(self):
        result = coverage([row('One', 2000), row('Two', 1999), row('Two', 2000)])
        self.assertEqual(result['distinct_countries'], 2)
        self.assertEqual(result['distinct_observed_years'], 2)
        for item in result['by_country'].values():
            self.assertEqual(item['interior_unobserved_year_ranges'], [])
            self.assertEqual(item['interior_unobserved_year_count'], 0)

    def test_composition_tracks_labels_without_inventing_rows(self):
        result = coverage([row('X', 2000, 'B'), row('X', 2002, 'A'),
                           row('Y', 2002, 'B'), row('Z', 2002, 'A')])
        self.assertEqual(result['by_observed_year'], [
            {'year': 2000, 'observed_country_count': 1,
             'countries_by_institution': {'B': ['X']}},
            {'year': 2002, 'observed_country_count': 3,
             'countries_by_institution': {'A': ['X', 'Z'], 'B': ['Y']}}])
        self.assertNotIn('2001', str(result['by_observed_year']))

    def test_missing_numeric_cells_are_not_missing_rows(self):
        result = coverage([row('X', y) for y in range(2000, 2003)])
        self.assertEqual(result['by_country']['X']['observed_year_count'], 3)
        self.assertEqual(result['by_country']['X']['interior_unobserved_year_count'], 0)

    def test_order_invariance_and_nonmutation(self):
        rows = [row('Z', 2010), row('A', 2008, 'B'), row('A', 2010)]
        before = [dict(r) for r in rows]
        self.assertEqual(coverage(rows), coverage(list(reversed(rows))))
        self.assertEqual(rows, before)

    def test_summary_retains_means_and_provenance(self):
        rows = [row('X', 2000, value=0), row('X', 2002, value=1),
                row('Y', 2002)]
        manifest = dict(data_kind='synthetic_test_fixture', source_url='https://example.invalid',
                        dataset_version='test-only', sha256='test-only')
        report = summarize(rows, manifest)
        for metric in report['groups_sorted_alphabetically_not_ranked']['A']['metrics'].values():
            self.assertEqual(metric, dict(n_observed=2, n_missing=1, mean=.5))
        self.assertEqual(report['total_country_years'], 3)
        self.assertEqual(report['coverage'], coverage(rows))
        self.assertEqual(report['sha256'], manifest['sha256'])
        self.assertIn('NOT HISTORICAL', report['synthetic_data_warning'])
