"""Prior-transition-fitted state/national mobility blending, not causal migration.

One numerical Brier coefficient is fitted on 2022 -> 2023 only, then reused
with 2023 input profiles to evaluate already-inspected 2024 aggregate outcomes.
"""
import argparse
from fractions import Fraction as F
import hashlib
import json
from math import fsum, isfinite
from pathlib import Path

from .geographic import (
    GEOGRAPHIES, METHODS as BASELINES, METRICS, STATES, extract_panel,
    fit_state_baselines, load_state_prior, state_excerpt,
)
from .ingest import AGES, GEO_ID, ROOT, load_verified, serialize
from .temporal import CATS, _counts, _score

CALIBRATION_ROOT = ROOT / 'prior_2022_states'
TABLE = 'acsdt1y2022-b07001-us-states.dat'
TABLE_URL = 'https://www2.census.gov/programs-surveys/acs/summary_file/2022/table-based-SF/data/1YRData/acsdt1y2022-b07001.dat'
META_URL = 'https://api.census.gov/data/2022/acs/acs1/groups/B07001.json'
METHODS = (*BASELINES, 'fixed_half_blend', 'calibrated_blend')


def load_calibration(root=CALIBRATION_ROOT, original_table=None):
    """Verify new 2022 source bytes without modifying any earlier snapshots."""
    root = Path(root)
    manifest = json.loads((root / 'manifest.json').read_text())
    if (manifest['schema'] != 'institutional-lab/acs-mobility-state-calibration-source/v1'
            or type(manifest['year']) is not int or manifest['year'] != 2022
            or manifest['geographies'] != list(GEOGRAPHIES)
            or set(manifest['sources']) != {TABLE, 'B07001.json'}):
        raise ValueError('Calibration source identity mismatch')
    blobs = {}
    for name, url in ((TABLE, TABLE_URL), ('B07001.json', META_URL)):
        blob = (root / 'raw' / name).read_bytes()
        entry = manifest['sources'][name]
        if (entry['url'] != url or entry['sha256'] != hashlib.sha256(blob).hexdigest()
                or type(entry['bytes']) is not int or entry['bytes'] != len(blob)):
            raise ValueError('Calibration source integrity/provenance mismatch')
        blobs[name] = blob
    original = manifest['complete_table_download']
    if (original['url'] != TABLE_URL or type(original['bytes']) is not int
            or original['bytes'] < len(blobs[TABLE])
            or len(original['sha256']) != 64 or state_excerpt(blobs[TABLE]) != blobs[TABLE]):
        raise ValueError('Calibration original/excerpt provenance mismatch')
    if original_table is not None:
        data = Path(original_table).read_bytes()
        if (len(data) != original['bytes'] or hashlib.sha256(data).hexdigest() != original['sha256']
                or state_excerpt(data) != blobs[TABLE]):
            raise ValueError('Original calibration table/excerpt mismatch')
    return extract_panel(blobs[TABLE], blobs['B07001.json']), blobs


def _panel_counts(panel):
    if set(panel) != set(GEOGRAPHIES):
        raise ValueError('Require complete national/state panel')
    counts = {s: _counts(panel[s]) for s in GEOGRAPHIES}
    for a in AGES:
        for c in CATS:
            if sum(counts[s][a][c] for s in STATES) != counts[GEO_ID][a][c]:
                raise ValueError('State-to-national counts must reconcile')
    return counts


def constrained_coefficient(a, b):
    """Numerical minimizer of C - 2*b*alpha + a*alpha**2 on [0,1]."""
    if any(type(x) not in (float, int) or not isfinite(x) for x in (a, b)) or a < 0:
        raise ValueError('Require finite coefficients and nonnegative curvature')
    if a == 0:
        if b != 0:
            raise ValueError('Zero profile difference requires zero cross term')
        return F(0)  # Explicit reproducible tie convention: national profile.
    return F(str(min(1.0, max(0.0, b / a))))


def calibrate(prior_panel, calibration_panel):
    """Fit one global state weight from a prior transition, with no target input.

    Each cell is weighted by its calibration-year estimated population mass.
    Exact cell coefficient terms are rounded to binary64 before math.fsum.
    The clipped coefficient's decimal representation is retained as a Fraction.
    """
    models = fit_state_baselines(prior_panel)
    counts = _panel_counts(calibration_panel)
    total = sum(sum(row.values()) for row in counts[GEO_ID].values())
    aa, bb, cc = [], [], []
    for s in STATES:
        for age in AGES:
            row = counts[s][age]
            n = sum(row.values())
            q = {c: F(row[c], n) for c in CATS}
            national, local = models[s]['national_age'][age], models[s]['state_age'][age]
            d = {c: local[c] - national[c] for c in CATS}
            w = F(n, total)
            aa.append(float(w * sum(d[c]**2 for c in CATS)))
            bb.append(float(w * sum(d[c] * (q[c] - national[c]) for c in CATS)))
            cc.append(float(w * sum((q[c] - national[c])**2 for c in CATS)))
    a, b, c = fsum(aa), fsum(bb), fsum(cc)
    weight = constrained_coefficient(a, b)
    return dict(state_weight=str(weight), national_weight=str(1-weight),
                numeric_state_weight=float(weight),
                unconstrained_state_weight=b/a if a else None,
                quadratic=dict(a=a, b=b, c=c),
                objective='2023 estimated-population-weighted within-cell excess Brier',
                coefficient_scope='One coefficient shared by all 51 states/DC, 15 age bins and five categories',
                zero_curvature_tie='Choose state weight zero (national profile)',
                fitting_transition=[2022, 2023])


def blend_baselines(prior_panel, state_weight):
    if type(state_weight) not in (int, F) or not 0 <= state_weight <= 1:
        raise ValueError('Require an exact state weight in [0,1]')
    models = fit_state_baselines(prior_panel)
    for s in STATES:
        for name, alpha in (('fixed_half_blend', F(1, 2)), ('calibrated_blend', state_weight)):
            models[s][name] = {
                a: {c: alpha * models[s]['state_age'][a][c]
                       + (1-alpha) * models[s]['national_age'][a][c] for c in CATS}
                for a in AGES}
    return models


def score_panel(models, panel):
    """Retain every matched cell and both evaluation weightings; exact cell math."""
    counts = _panel_counts(panel)
    population = {s: sum(sum(r.values()) for r in counts[s].values()) for s in GEOGRAPHIES}
    by_state, exact_state, pooled_state = {}, {}, {}
    comparisons = {metric: {'cells': dict(blend_lower=0, state_age_lower=0, equal=0),
                            'states': dict(blend_lower=0, state_age_lower=0, equal=0)}
                   for metric in ('total_variation', 'excess_brier')}
    for s in STATES:
        weights = {a: F(sum(counts[s][a].values()), population[s]) for a in AGES}
        observed = {a: {c: F(counts[s][a][c], sum(counts[s][a].values())) for c in CATS} for a in AGES}
        cells = {m: {a: _score(models[s][m][a], observed[a]) for a in AGES} for m in METHODS}
        exact_state[s] = {m: {metric: sum(weights[a]*cells[m][a][metric] for a in AGES)
                              for metric in METRICS} for m in METHODS}
        pooled_state[s] = {m: {c: sum(weights[a]*models[s][m][a][c] for a in AGES)
                               for c in CATS} for m in METHODS}
        by_state[s] = dict(target_population=population[s], methods={m: dict(
            by_age={a: {k: float(cells[m][a][k]) for k in METRICS} for a in AGES},
            target_age_weighted_scores={k: float(v) for k, v in exact_state[s][m].items()}) for m in METHODS})
        for metric, comp in comparisons.items():
            differences = [cells['calibrated_blend'][a][metric]-cells['state_age'][a][metric] for a in AGES]
            state_diff = exact_state[s]['calibrated_blend'][metric]-exact_state[s]['state_age'][metric]
            for level, ds in (('cells', differences), ('states', [state_diff])):
                for d in ds:
                    comp[level]['blend_lower' if d < 0 else 'state_age_lower' if d > 0 else 'equal'] += 1
    summaries = {}
    for label, weights in (
            ('target_state_and_age', {s: F(population[s], population[GEO_ID]) for s in STATES}),
            ('equal_state_target_age', {s: F(1, len(STATES)) for s in STATES})):
        summaries[label] = {m: {k: fsum(float(weights[s]*exact_state[s][m][k]) for s in STATES)
                                for k in METRICS} for m in METHODS}
    observed = {c: F(sum(counts[GEO_ID][a][c] for a in AGES), population[GEO_ID]) for c in CATS}
    pooled = {m: {c: sum(F(population[s], population[GEO_ID])*pooled_state[s][m][c] for s in STATES)
                   for c in CATS} for m in METHODS}
    return dict(score_summaries=summaries, by_state=by_state, calibrated_blend_vs_state_age=comparisons,
                target_composition_standardized_national={m: dict(
                    probabilities={c: float(v) for c, v in pooled[m].items()},
                    scores={k: float(v) for k, v in _score(pooled[m], observed).items()}) for m in METHODS})


def evaluate(calibration_root=CALIBRATION_ROOT):
    older, older_blobs = load_calibration(calibration_root)
    prior, prior_blobs = load_state_prior()
    fit = calibrate(older, prior)
    models = blend_baselines(prior, F(fit['state_weight']))
    # Only now read 2024. It cannot choose alpha or enter any prediction.
    target_blobs = load_verified(ROOT)
    target = extract_panel(target_blobs['acsdt1y2024-b07001.dat'], target_blobs['B07001.json'])
    calibration_scores = score_panel(blend_baselines(older, F(fit['state_weight'])), prior)
    return dict(
        schema='institutional-lab/acs-mobility-shrinkage/v1',
        evaluation_role='retrospective_development_transfer_after_prior_transition_calibration',
        calibration=fit, prediction_input_year=2023, evaluation_year=2024,
        methods=list(METHODS), geographies=list(STATES), age_bins=list(AGES), categories=list(CATS),
        coverage=dict(states_and_dc=51, age_bins=15, state_age_cells=765, categories=5,
                      count_moe_pairs_per_year=4992),
        source_sha256={str(y): {n: hashlib.sha256(b).hexdigest() for n,b in blobs.items()}
                       for y,blobs in ((2022, older_blobs), (2023, prior_blobs), (2024, target_blobs))},
        prediction_recipe='alpha * input-year state-age shares + (1-alpha) * input-year national-age shares; exact source ratios and retained rational alpha; fixed_half uses alpha=1/2',
        numeric_encoding='Binary64 fsum calibration normal equations; clipped decimal alpha retained exactly. Exact Fraction prediction/cell/state/pooled arithmetic; binary64 displayed scores; fsum rounded exact weighted state scores.',
        calibration_score_summaries=calibration_scores['score_summaries'],
        evaluation=score_panel(models, target),
        held_out_validation_established=False, prospective_issuance_established=False,
        causal_policy_effect_identified=False, institutional_ranking_established=False,
        integrated_society_calibrated=False,
        limitations=[
            'This model family was chosen after 2024 had been inspected. Prior-transition-only parameter fitting is not an untouched holdout, prospective forecast or proof of generalization.',
            'Only one calibration transition is available. No 2024 loss, weight or outcome enters the coefficient or input profiles; 2023 is both calibration outcome and next-transition prediction input.',
            'One shared coefficient is fitted to estimated-population-weighted Brier, not TV, equal-state error, individual records, policy responses or uncertainty. Fixed half and all five earlier baselines are retained.',
            'Current-resident endpoint proportions include household and group-quarters residents age 1+. They are not departure hazards, complete move histories, migration causes or institutional quality.',
            'National profiles include every state. There is no geographic holdout or independent evidence from national versus state totals. State and age partitions reconcile exactly; MOEs do not add.',
            'National-to-state blending can assign nonzero probability to geographic structural zeros, notably DC different-county/same-state. This is an unconstrained descriptive comparator, not a physically feasible movement simulator.',
            'All source count MOEs are retained. No covariance, confidence interval, significance, effective sample size or independence is inferred from aggregate survey masses or cell/state win counts.',
            'Population controls, nonresponse, imputation and overlapping interview/lookback windows matter; the 2024 international-migration methodology changed. No cross-year linked person histories are supplied.',
            'Target composition weights apply only in scoring and pooled standardization. No method forecasts population mass; pooled errors can cancel while within-cell errors remain.',
            'No existing source, simulation mechanism or default model is changed. No new formal theorem, simulation assay, fairness result or whole-society validation is claimed.',
        ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--original-2022-table', type=Path)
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
        if args.original_2022_table is not None:
            load_calibration(original_table=args.original_2022_table)
        report = evaluate()
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open('xb') as stream:
            stream.write(serialize(report))
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
