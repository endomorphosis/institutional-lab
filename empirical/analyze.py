"""Strict observed-data boundary. Descriptive summaries are not causal estimates."""
import argparse
import csv
import hashlib
import io
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import mean
from urllib.parse import urlparse

FIELDS = ('country', 'year', 'institution', 'executive_constraints', 'gdp_per_capita',
          'life_expectancy', 'leader_transition')
NUMERIC = ('executive_constraints', 'gdp_per_capita', 'life_expectancy', 'leader_transition')
WARNING = ('Unadjusted descriptive comparisons only: not causal effects, a ranking of regimes, '
           'or an empirical refutation of any political theory. Missing rows and unobserved '
           'countries are not identifiable from this file alone.')


def ingest(csv_path, manifest_path):
    raw = Path(csv_path).read_bytes()
    manifest = json.loads(Path(manifest_path).read_text())
    if not isinstance(manifest, dict):
        raise ValueError('Provenance manifest must be a JSON object')
    for key in ('source_url', 'dataset_version', 'sha256', 'data_kind', 'variable_mapping'):
        if not manifest.get(key):
            raise ValueError('Missing provenance field: ' + key)
    if any(not isinstance(manifest[k], str) for k in ('source_url', 'dataset_version', 'sha256', 'data_kind')):
        raise ValueError('Provenance identifiers must be strings')
    parsed = urlparse(manifest['source_url'])
    if parsed.scheme not in ('https', 'http') or not parsed.netloc:
        raise ValueError('source_url must identify an HTTP(S) source; it is not fetched')
    if manifest['data_kind'] not in ('observed', 'synthetic_test_fixture'):
        raise ValueError('data_kind must be observed or synthetic_test_fixture')
    if hashlib.sha256(raw).hexdigest() != manifest['sha256']:
        raise ValueError('Dataset SHA-256 mismatch')
    if not isinstance(manifest['variable_mapping'], dict) or any(
        not manifest['variable_mapping'].get(k) for k in FIELDS
    ):
        raise ValueError('variable_mapping must document every normalized field')
    # Parse the exact bytes whose hash was verified, never reopen a mutable path.
    with io.StringIO(raw.decode('utf-8-sig'), newline='') as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames != list(FIELDS):
            raise ValueError('CSV must have exactly the ordered documented schema')
        rows, seen = [], set()
        for line, row in enumerate(reader, 2):
            if None in row or any(v is None for v in row.values()):
                raise ValueError(f'Row {line}: wrong column count')
            row = {k: v.strip() for k, v in row.items()}
            if not row['country'] or not row['institution'] or not row['year']:
                raise ValueError(f'Row {line}: country, year and institution are required')
            try:
                row['year'] = int(row['year'])
            except ValueError as exc:
                raise ValueError(f'Row {line}: year must be an integer') from exc
            if not 1 <= row['year'] <= 9999:
                raise ValueError(f'Row {line}: year outside 1..9999')
            key = (row['country'], row['year'])
            if key in seen:
                raise ValueError(f'Row {line}: duplicate country-year {key}')
            seen.add(key)
            for field in NUMERIC:
                if row[field] == '':
                    row[field] = None
                    continue
                try:
                    value = float(row[field])
                except ValueError as exc:
                    raise ValueError(f'Row {line}: invalid {field}') from exc
                if not math.isfinite(value) or value < 0:
                    raise ValueError(f'Row {line}: {field} must be finite and nonnegative')
                if field == 'executive_constraints' and value > 1:
                    raise ValueError(f'Row {line}: constraints must be normalized to [0,1]')
                if field == 'leader_transition' and value not in (0, 1):
                    raise ValueError(f'Row {line}: leader_transition must be 0, 1 or blank')
                row[field] = value
            rows.append(row)
    if not rows:
        raise ValueError('Dataset contains no observations')
    return rows, manifest



def coverage(rows):
    """Describe support in validated rows, not historical existence or missingness."""
    countries, years = defaultdict(list), defaultdict(lambda: defaultdict(list))
    for row in rows:
        countries[row['country']].append(row['year'])
        years[row['year']][row['institution']].append(row['country'])
    by_country = {}
    for country, observed in sorted(countries.items()):
        observed = sorted(observed)
        gaps = [{'first_year': a + 1, 'last_year': b - 1, 'count': b - a - 1}
                for a, b in zip(observed, observed[1:]) if b > a + 1]
        by_country[country] = {
            'first_observed_year': observed[0], 'last_observed_year': observed[-1],
            'observed_year_count': len(observed),
            'interior_unobserved_year_count': sum(g['count'] for g in gaps),
            'interior_unobserved_year_ranges': gaps,
        }
    return {
        'scope': 'Observed support only. Interior gaps need not be missing observations: '
                 'country existence, boundaries and source inclusion require external metadata. '
                 'No expected country roster or observation window is assumed; absence before '
                 'first or after last observation and wholly absent countries are not diagnosed. '
                 'Observed rows with missing numeric cells still count as present.',
        'distinct_countries': len(countries),
        'distinct_observed_years': len(years),
        'by_country': by_country,
        'by_observed_year': [
            {'year': year, 'observed_country_count': sum(len(v) for v in groups.values()),
             'countries_by_institution': {label: sorted(names)
                                          for label, names in sorted(groups.items())}}
            for year, groups in sorted(years.items())
        ],
    }

def summarize(rows, manifest):
    groups = defaultdict(list)
    for row in rows:
        groups[row['institution']].append(row)
    output = {}
    for label, group in sorted(groups.items()):
        metrics = {}
        for field in NUMERIC:
            values = [r[field] for r in group if r[field] is not None]
            metrics[field] = {'n_observed': len(values), 'n_missing': len(group) - len(values),
                              'mean': mean(values) if values else None}
        output[label] = {'country_years': len(group),
                         'distinct_countries': len({r['country'] for r in group}),
                         'metrics': metrics}
    return {'warning': WARNING, 'data_kind': manifest['data_kind'],
            'synthetic_data_warning': ('TEST DATA ONLY, NOT HISTORICAL EVIDENCE'
                                      if manifest['data_kind'] == 'synthetic_test_fixture' else None),
            'source_url': manifest['source_url'], 'dataset_version': manifest['dataset_version'],
            'sha256': manifest['sha256'], 'total_country_years': len(rows), 'coverage': coverage(rows),
            'groups_sorted_alphabetically_not_ranked': output}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv_path')
    parser.add_argument('manifest_path')
    args = parser.parse_args()
    try:
        rows, manifest = ingest(args.csv_path, args.manifest_path)
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(json.dumps(summarize(rows, manifest), indent=2, allow_nan=False))


if __name__ == '__main__':
    main()
