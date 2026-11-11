"""Prior-year ACS endpoint-composition baselines, not migration hazards.

2023 alone supplies fitted distributions. Already-inspected 2024 estimates
supply outcomes and explicitly named evaluation weights, never fitting inputs.
All calculations are exact ratios of retained survey estimates, not microdata.
"""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from .ingest import AGES, CATEGORIES, GEO_ID, ROOT, extract, load_verified, serialize

PRIOR_ROOT = ROOT / 'prior_2023'
TABLE = 'acsdt1y2023-b07001-national.dat'
TABLE_URL = 'https://www2.census.gov/programs-surveys/acs/summary_file/2023/table-based-SF/data/1YRData/acsdt1y2023-b07001.dat'
META_URL = 'https://api.census.gov/data/2023/acs/acs1/groups/B07001.json'
CATS = CATEGORIES[1:]
METHODS = ('prior_age_profile', 'prior_pooled', 'always_same_house')


def national_excerpt(data):
    """Preserve source bytes/line endings; reject absent or duplicate national rows."""
    lines = data.splitlines(keepends=True)
    selected = [line for line in lines[1:] if line.startswith(b'0100000US|')]
    if not lines or len(selected) != 1:
        raise ValueError('Require one national row in original table')
    return lines[0] + selected[0]


def load_prior(root=PRIOR_ROOT, original_table=None):
    """Verify retained 2023 bytes and labels; optionally verify original extraction.

    The manifest is a local integrity anchor, not authentication against a
    coordinated rewrite. The complete original table is deliberately external.
    """
    root = Path(root)
    manifest = json.loads((root / 'manifest.json').read_text())
    if (manifest['schema'] != 'institutional-lab/acs-mobility-prior-source/v1'
            or type(manifest['year']) is not int or manifest['year'] != 2023
            or manifest['geography'] != GEO_ID
            or set(manifest['sources']) != {TABLE, 'B07001.json'}):
        raise ValueError('Prior-year source identity mismatch')
    blobs = {}
    for name, url in ((TABLE, TABLE_URL), ('B07001.json', META_URL)):
        blob = (root / 'raw' / name).read_bytes()
        entry = manifest['sources'][name]
        if (entry['url'] != url or entry['sha256'] != hashlib.sha256(blob).hexdigest()
                or type(entry['bytes']) is not int or entry['bytes'] != len(blob)):
            raise ValueError('Prior-year source integrity/provenance mismatch')
        blobs[name] = blob
    if len(blobs[TABLE].splitlines()) != 2 or national_excerpt(blobs[TABLE]) != blobs[TABLE]:
        raise ValueError('Retained table must be the exact two-line national excerpt')
    original = manifest['complete_table_download']
    if original['url'] != TABLE_URL:
        raise ValueError('Original table provenance mismatch')
    if original_table is not None:
        data = Path(original_table).read_bytes()
        if (original['sha256'] != hashlib.sha256(data).hexdigest()
                or type(original['bytes']) is not int or original['bytes'] != len(data)
                or national_excerpt(data) != blobs[TABLE]):
            raise ValueError('Original table/excerpt reproduction mismatch')
    return extract(blobs[TABLE], blobs['B07001.json']), blobs


def _counts(rows):
    """Validate a complete extracted table before consuming any ratios."""
    expected = {(age, category) for age in ('1 year and over', *AGES)
                for category in CATEGORIES}
    values = {}
    for row in rows:
        key = (row['age'], row['category'])
        n = row['estimate']
        if key not in expected or key in values or type(n) is not int or n < 0:
            raise ValueError('Require unique complete nonnegative integer table cells')
        values[key] = n
    if set(values) != expected:
        raise ValueError('Require all 96 table cells')
    counts = {age: {c: values[age, c] for c in CATS} for age in AGES}
    for age in ('1 year and over', *AGES):
        if values[age, 'total'] <= 0 or sum(values[age, c] for c in CATS) != values[age, 'total']:
            raise ValueError('Positive age totals and category reconciliation required')
    for c in CATEGORIES:
        if sum(values[a, c] for a in AGES) != values['1 year and over', c]:
            raise ValueError('Age partition reconciliation required')
    return counts


def fit_baselines(prior_rows):
    """Fit endpoint-category shares from one prior table, with no target argument.

    Return exact per-age distributions for a saturated age profile, pooled
    age-blind baseline, and transparent deterministic no-change baseline.
    They describe current-resident endpoints, not origin-population exit risks.
    """
    counts = _counts(prior_rows)
    total = sum(sum(row.values()) for row in counts.values())
    pooled = {c: F(sum(row[c] for row in counts.values()), total) for c in CATS}
    return {
        'prior_age_profile': {a: {c: F(counts[a][c], sum(counts[a].values())) for c in CATS} for a in AGES},
        'prior_pooled': {a: dict(pooled) for a in AGES},
        'always_same_house': {a: {c: F(c == 'same_house') for c in CATS} for a in AGES},
    }


def _score(p, q):
    if (set(p) != set(CATS) or set(q) != set(CATS)
            or any(type(v) not in (int, F) or v < 0 for r in (p, q) for v in r.values())
            or sum(p.values()) != 1 or sum(q.values()) != 1):
        raise ValueError('Require exact categorical probability distributions')
    excess = sum((p[c] - q[c]) ** 2 for c in CATS)
    outcome = 1 - sum(q[c] ** 2 for c in CATS)
    expected = 1 + sum(p[c] ** 2 - 2 * p[c] * q[c] for c in CATS)
    if expected != outcome + excess:
        raise ArithmeticError('Brier decomposition mismatch')
    return dict(total_variation=F(sum(abs(p[c] - q[c]) for c in CATS), 2),
                expected_categorical_brier=expected,
                observed_distribution_term=outcome, excess_brier=excess)


def _jsonable(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, dict):
        return {k: _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    return value


def evaluate(prior_root=PRIOR_ROOT, target_root=ROOT):
    prior_rows, prior_blobs = load_prior(prior_root)
    # Fitting happens before target evidence is loaded, with no target parameter.
    models = fit_baselines(prior_rows)
    target_blobs = load_verified(Path(target_root))
    target_rows = extract(target_blobs['acsdt1y2024-b07001.dat'], target_blobs['B07001.json'])
    tables = {2023: _counts(prior_rows), 2024: _counts(target_rows)}
    populations = {y: {a: sum(r.values()) for a, r in table.items()} for y, table in tables.items()}
    totals = {y: sum(populations[y].values()) for y in tables}
    weights = {'equal_age': {a: F(1, len(AGES)) for a in AGES},
               'prior_2023_age': {a: F(populations[2023][a], totals[2023]) for a in AGES},
               'target_2024_age': {a: F(populations[2024][a], totals[2024]) for a in AGES}}
    observed = {a: {c: F(tables[2024][a][c], populations[2024][a]) for c in CATS} for a in AGES}
    pooled_observed = {c: F(sum(row[c] for row in tables[2024].values()), totals[2024]) for c in CATS}
    results = {}
    for method in METHODS:
        by_age = {a: dict(probabilities=models[method][a], observed_shares=observed[a],
                          share_difference={c: models[method][a][c] - observed[a][c] for c in CATS},
                          scores=_score(models[method][a], observed[a])) for a in AGES}
        metrics = tuple(by_age[AGES[0]]['scores'])
        summaries = {name: {metric: sum(w[a] * by_age[a]['scores'][metric] for a in AGES)
                            for metric in metrics} for name, w in weights.items()}
        # This pooled prediction CONDITIONS on target-year age composition.
        # It is not a prediction of population counts or future age weights.
        pooled = {c: sum(weights['target_2024_age'][a] * models[method][a][c] for a in AGES) for c in CATS}
        results[method] = dict(by_age=by_age, age_weighted_scores=summaries,
            target_age_standardized_pooled_probabilities=pooled,
            target_age_standardized_pooled_scores=_score(pooled, pooled_observed))
    return _jsonable(dict(
        schema='institutional-lab/acs-mobility-temporal/v1',
        evaluation_role='retrospective_development_comparison_of_observed_aggregate_tables',
        training_year=2023, target_year=2024, geography=GEO_ID,
        categories=CATS, age_bins=AGES, estimate_units='survey-estimated current-resident persons age 1+',
        probability_encoding='exact rational strings',
        source_sha256={str(y): {n: hashlib.sha256(b).hexdigest() for n, b in blobs.items()}
                       for y, blobs in ((2023, prior_blobs), (2024, target_blobs))},
        source_observations={'2023': prior_rows, '2024': target_rows},
        estimated_population_totals={str(y): n for y, n in totals.items()},
        evaluation_age_weights=weights, pooled_target_shares=pooled_observed, methods=results,
        held_out_validation_established=False, prospective_issuance_established=False,
        integrated_society_calibrated=False, causal_policy_effect_identified=False,
        uncertainty='Source count MOEs retained; no derived share uncertainty, independence, effective sample size, significance test or confidence interval is inferred.',
        limitations=[
            '2024 was already inspected before this comparison was designed; no untouched holdout or forecast issuance is claimed.',
            '2023 alone supplies probability estimates. Target-year weights are used only for clearly labeled descriptive evaluation and pooled standardization.',
            'These are endpoint composition probabilities among current residents, not annual move events, origin-based hazards, individual longitudinal validation or policy-induced exit.',
            '2023 and 2024 ACS use different population-control vintages; the 2024 international-migration methodology change can affect comparisons.',
            'Cross-sections are not linked individual histories; no household, income, political exposure or migration-motive joint is observed.',
            'Annual interview/lookback windows can overlap across years; the two tables are not assumed statistically independent.',
            'Brier scores use survey-estimated masses, not independent individual trials; the observed-distribution term is not model error.',
            'Equal-age, prior-age and target-age summaries answer different questions. Pooled discrepancy can conceal opposite age-specific errors.',
            'No simulation parameter, strategic-game utility, admission quota, empirical source snapshot or historical result is modified.',
        ]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--original-2023-table', type=Path, help='Optionally verify the complete original download and exact national extraction')
    args = parser.parse_args()
    if args.output.is_symlink():
        parser.error('refusing an output symlink')
    output = args.output.resolve()
    repo = ROOT.parents[1]
    if any(output == p or p in output.parents for p in (repo / 'empirical', repo / 'history')):
        parser.error('output must be outside empirical input and historical trees')
    if output.exists():
        parser.error('refusing to overwrite an existing report')
    try:
        if args.original_2023_table is not None:
            load_prior(original_table=args.original_2023_table)
        result = evaluate()
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open('xb') as stream:
            stream.write(serialize(result))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
