"""Matched state/age ACS endpoint baselines, not institutional quality estimates.

All 51 state/DC geographies are required, with no outcome-based exclusions.
The four prior-only models cross state vs national and age vs pooled fitting.
Exact rational cell scores are accumulated as documented binary64 summaries.
"""
import argparse
from fractions import Fraction as F
import hashlib
import json
from math import fsum
from pathlib import Path

from .ingest import AGES, CATEGORIES, GEO_ID, ROOT, extract, load_verified, serialize
from .temporal import CATS, PRIOR_ROOT, TABLE_URL, _counts, _score, fit_baselines, load_prior

STATE_CODES = ('01', '02', '04', '05', '06', '08', '09', '10', '11', '12',
               '13', '15', '16', '17', '18', '19', '20', '21', '22', '23',
               '24', '25', '26', '27', '28', '29', '30', '31', '32', '33',
               '34', '35', '36', '37', '38', '39', '40', '41', '42', '44',
               '45', '46', '47', '48', '49', '50', '51', '53', '54', '55', '56')
STATES = tuple('0400000US' + code for code in STATE_CODES)
GEOGRAPHIES = (GEO_ID, *STATES)
STATE_ROOT = ROOT / 'prior_2023_states'
TABLE = 'acsdt1y2023-b07001-us-states.dat'
METHODS = ('state_age', 'national_age', 'state_pooled', 'national_pooled', 'always_same_house')
METRICS = ('total_variation', 'expected_categorical_brier', 'excess_brier')


def state_excerpt(data):
    """Retain the original header, US and all 51 state/DC rows, byte-for-byte."""
    lines = data.splitlines(keepends=True)
    wanted = {g.encode() for g in GEOGRAPHIES}
    selected = [line for line in lines[1:] if line.split(b'|', 1)[0] in wanted]
    if (not lines or len(selected) != len(wanted)
            or {line.split(b'|', 1)[0] for line in selected} != wanted):
        raise ValueError('Require one US and each of the 51 state/DC rows')
    return lines[0] + b''.join(selected)


def extract_panel(data, metadata):
    """Validate all 52 tables and all 96 state-to-national count identities.

    MOEs are retained, not summed: survey covariance is unavailable here.
    """
    excerpt = state_excerpt(data)
    lines = excerpt.splitlines(keepends=True)
    panel = {}
    for line in lines[1:]:
        geography = line.split(b'|', 1)[0].decode('ascii')
        panel[geography] = extract(lines[0] + line, metadata, geography=geography)
    for i in range(96):
        if sum(panel[s][i]['estimate'] for s in STATES) != panel[GEO_ID][i]['estimate']:
            raise ValueError('State-to-national estimate reconciliation mismatch')
    return panel


def load_state_prior(root=STATE_ROOT, prior_root=PRIOR_ROOT, original_table=None):
    """Use the previously retrieved official table's anchored byte excerpt."""
    root, prior_root = Path(root), Path(prior_root)
    national_rows, prior_blobs = load_prior(prior_root, original_table=original_table)
    existing = json.loads((prior_root / 'manifest.json').read_text())
    manifest = json.loads((root / 'manifest.json').read_text())
    data = (root / TABLE).read_bytes()
    if (manifest['schema'] != 'institutional-lab/acs-mobility-state-source/v1'
            or type(manifest['year']) is not int or manifest['year'] != 2023
            or manifest['geographies'] != list(GEOGRAPHIES)
            or manifest['complete_table_download'] != existing['complete_table_download']
            or manifest['retrieved_at_utc'] != existing['retrieved_at_utc']
            or manifest['source']['url'] != TABLE_URL
            or manifest['source']['sha256'] != hashlib.sha256(data).hexdigest()
            or type(manifest['source']['bytes']) is not int
            or manifest['source']['bytes'] != len(data)
            or state_excerpt(data) != data):
        raise ValueError('State prior source integrity/provenance mismatch')
    if original_table is not None and state_excerpt(Path(original_table).read_bytes()) != data:
        raise ValueError('Original state excerpt reproduction mismatch')
    panel = extract_panel(data, prior_blobs['B07001.json'])
    if panel[GEO_ID] != national_rows:
        raise ValueError('Prior national observation mismatch')
    return panel, {'state_table': data, 'metadata': prior_blobs['B07001.json']}


def fit_state_baselines(prior_panel):
    """Fit only the supplied prior; no target counts, weights or outcomes enter."""
    if set(prior_panel) != set(GEOGRAPHIES):
        raise ValueError('Require complete national/state prior panel')
    counts = {g: _counts(prior_panel[g]) for g in GEOGRAPHIES}
    for a in AGES:
        for c in CATS:
            if sum(counts[s][a][c] for s in STATES) != counts[GEO_ID][a][c]:
                raise ValueError('Prior state-to-national reconciliation mismatch')
    national = fit_baselines(prior_panel[GEO_ID])
    models = {}
    for state in STATES:
        local = fit_baselines(prior_panel[state])
        models[state] = {
            'state_age': local['prior_age_profile'],
            'national_age': national['prior_age_profile'],
            'state_pooled': local['prior_pooled'],
            'national_pooled': national['prior_pooled'],
            'always_same_house': national['always_same_house'],
        }
    return models


def _floats(scores):
    return {k: float(v) for k, v in scores.items()}


def evaluate(prior_root=STATE_ROOT, national_prior_root=PRIOR_ROOT, target_root=ROOT):
    prior, prior_blobs = load_state_prior(prior_root, national_prior_root)
    models = fit_state_baselines(prior)  # Fit before loading any target evidence.
    target_blobs = load_verified(Path(target_root))
    target = extract_panel(target_blobs['acsdt1y2024-b07001.dat'], target_blobs['B07001.json'])
    populations = {y: {g: panel[g][0]['estimate'] for g in GEOGRAPHIES}
                   for y, panel in ((2023, prior), (2024, target))}
    by_state, exact_state_scores, exact_pooled = {}, {}, {}
    cell_comparison = {metric: dict(state_age_lower=0, national_age_lower=0, equal=0)
                       for metric in ('total_variation', 'excess_brier')}
    state_comparison = {metric: dict(state_age_lower=0, national_age_lower=0, equal=0)
                        for metric in cell_comparison}
    for state in STATES:
        counts = _counts(target[state])
        age_mass = {a: sum(counts[a].values()) for a in AGES}
        weights = {a: F(age_mass[a], populations[2024][state]) for a in AGES}
        observed = {a: {c: F(counts[a][c], age_mass[a]) for c in CATS} for a in AGES}
        cell_scores = {m: {a: _score(models[state][m][a], observed[a]) for a in AGES}
                       for m in METHODS}
        exact_state_scores[state] = {
            m: {metric: sum(weights[a] * cell_scores[m][a][metric] for a in AGES)
                for metric in METRICS} for m in METHODS}
        exact_pooled[state] = {
            m: {c: sum(weights[a] * models[state][m][a][c] for a in AGES)
                for c in CATS} for m in METHODS}
        for metric in cell_comparison:
            for a in AGES:
                d = cell_scores['state_age'][a][metric] - cell_scores['national_age'][a][metric]
                key = 'state_age_lower' if d < 0 else 'national_age_lower' if d > 0 else 'equal'
                cell_comparison[metric][key] += 1
            d = exact_state_scores[state]['state_age'][metric] - exact_state_scores[state]['national_age'][metric]
            key = 'state_age_lower' if d < 0 else 'national_age_lower' if d > 0 else 'equal'
            state_comparison[metric][key] += 1
        pooled_observed = {c: F(sum(counts[a][c] for a in AGES), populations[2024][state]) for c in CATS}
        by_state[state] = dict(
            prior_population=populations[2023][state], target_population=populations[2024][state],
            target_age_weights={a: str(weights[a]) for a in AGES},
            methods={m: dict(
                by_age={a: _floats({k: cell_scores[m][a][k] for k in METRICS}) for a in AGES},
                target_age_weighted_scores=_floats(exact_state_scores[state][m]),
                target_age_standardized_pooled_scores=_floats(_score(exact_pooled[state][m], pooled_observed)))
                for m in METHODS})
    target_state_weights = {s: F(populations[2024][s], populations[2024][GEO_ID]) for s in STATES}
    summaries = {}
    for name, weights in (
            ('equal_state_target_age', {s: F(1, len(STATES)) for s in STATES}),
            ('target_state_and_age', target_state_weights)):
        summaries[name] = {
            m: {metric: fsum(float(weights[s] * exact_state_scores[s][m][metric]) for s in STATES)
                for metric in METRICS} for m in METHODS}
    # Five category sums across 51 states can have large rational denominators;
    # keep the exact pooled calculation internal and round only final scores.
    pooled_observed = {c: F(sum(r['estimate'] for r in target[GEO_ID]
                              if r['age'] in AGES and r['category'] == c), populations[2024][GEO_ID]) for c in CATS}
    pooled = {m: {c: sum(target_state_weights[s] * exact_pooled[s][m][c] for s in STATES)
                  for c in CATS} for m in METHODS}
    def ratios(row):
        return {c: str(row[c]) for c in CATS}
    fitted = dict(
        state_age={s: {a: ratios(models[s]['state_age'][a]) for a in AGES} for s in STATES},
        state_pooled={s: ratios(models[s]['state_pooled'][AGES[0]]) for s in STATES},
        national_age={a: ratios(models[STATES[0]]['national_age'][a]) for a in AGES},
        national_pooled=ratios(models[STATES[0]]['national_pooled'][AGES[0]]),
        always_same_house=ratios(models[STATES[0]]['always_same_house'][AGES[0]]))
    return dict(
        schema='institutional-lab/acs-mobility-geographic/v1',
        evaluation_role='retrospective_development_comparison_of_observed_aggregate_tables',
        training_year=2023, target_year=2024,
        coverage=dict(states_and_dc=len(STATES), age_bins=len(AGES), state_age_cells=len(STATES)*len(AGES),
                      categories=len(CATS), count_moe_pairs_per_year=len(GEOGRAPHIES)*96),
        geographies=list(STATES), age_bins=list(AGES), categories=list(CATS), methods=list(METHODS),
        numeric_encoding='Exact Fraction fitting, cell and state scores, and pooled probabilities; binary64 displayed scores; fsum of rounded exact weighted state terms for cross-state means.',
        source_sha256={str(y): {n: hashlib.sha256(b).hexdigest() for n, b in blobs.items()}
                       for y, blobs in ((2023, prior_blobs), (2024, target_blobs))},
        source_observations='All estimates and 90% count MOEs remain in the hash-verified source tables; no count, MOE, cell or state is imputed or omitted.',
        estimated_population_totals={str(y): populations[y][GEO_ID] for y in populations},
        fitted_2023_probabilities=fitted,
        score_summaries=summaries, by_state=by_state,
        state_age_vs_national_age=dict(state_age_cells=cell_comparison, target_age_weighted_states=state_comparison),
        target_composition_standardized_national={m: dict(
            probabilities=_floats(pooled[m]), scores=_floats(_score(pooled[m], pooled_observed))) for m in METHODS},
        held_out_validation_established=False, prospective_issuance_established=False,
        causal_policy_effect_identified=False, institutional_ranking_established=False,
        integrated_society_calibrated=False,
        limitations=[
            '2024 was already inspected before this comparison; all 51 states/DC are included, but this is not an untouched holdout or prospective forecast.',
            'State is current residence, not origin state; endpoint shares are not migration hazards, all move events, migration motives or institutional quality.',
            'Age is current interview age; both household and group-quarters residents age 1+ are included. Same-house includes returners, and from-abroad includes Puerto Rico and US Island Areas.',
            'State-specific estimates contain fewer survey observations and more sampling variability. No survey covariance, standard error, confidence interval, significance test or independent sample size is inferred from counts or win totals.',
            'All models use 2023 only. 2024 state and age weights condition evaluation and pooled standardization, not fitting; none of the methods forecasts population counts.',
            'The 2x2 comparison crosses state/national geography with age/pooled fitting: at most 3060 state_age, 60 national_age, 204 state_pooled and 4 national_pooled free proportions before structural zeros. Same-house has none.',
            'National training includes each state in 2023: this is temporal comparison, not geographic holdout. County/state geometry and structural zeros, particularly DC, affect endpoint composition.',
            'State-to-national estimate partitions reconcile exactly, but MOEs do not add and national and state observations are not independent evidence.',
            'ACS population-control vintages and the 2024 international-migration methodology differ; interview/lookback windows can overlap and cross-sections are not linked person histories.',
            'Pooled discrepancies allow offsetting state/age errors. Equal-state and population-weighted summaries answer different questions; neither estimates a policy effect or fairness.',
            'No simulation mechanism, strategic-game parameter, historical result or frozen source snapshot is altered. No new Lean theorem is claimed.',
        ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--original-2023-table', type=Path)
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
            load_state_prior(original_table=args.original_2023_table)
        report = evaluate()
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open('xb') as stream:
            stream.write(serialize(report))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
