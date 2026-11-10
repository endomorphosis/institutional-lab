"""Matched log scores of frozen transition forecasts; no smoothing or refitting."""
import argparse
from fractions import Fraction as F
import hashlib
import json
import math
from pathlib import Path

from institutional_lab.cohort_share_forecast import _distribution
from institutional_lab.empirical_exit_game import _hash
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from .online_blend_brier import evaluate as brier_evaluate, METHODS, WEIGHTINGS, _endpoint_index
from .rolling_share_forecast import evaluate as rolling_evaluate

COMPONENTS = ('expected_log_loss', 'observed_entropy', 'excess_log_loss')
POS_INF = 'positive_infinity'
NEG_INF = 'negative_infinity'
UNDEFINED = 'undefined_infinity_minus_infinity'


def _log(value):
    # Avoid converting a positive exact probability to zero before taking log.
    return math.log(value.numerator) - math.log(value.denominator)


def log_decomposition(predicted, observed):
    p, q = _distribution(predicted), _distribution(observed)
    entropy = math.fsum(-float(v) * _log(v) for v in q if v)
    if any(v > 0 and u == 0 for u, v in zip(p, q)):
        return dict(expected_log_loss=POS_INF, observed_entropy=entropy,
                    excess_log_loss=POS_INF)
    expected = math.fsum(-float(v) * _log(u) for u, v in zip(p, q) if v)
    excess = math.fsum(float(v) * (_log(v) - _log(u)) for u, v in zip(p, q) if v)
    if not all(math.isfinite(x) for x in (entropy, expected, excess)):
        raise ValueError('finite log score arithmetic required')
    if excess < -1e-12 or not math.isclose(expected, entropy + excess, abs_tol=1e-12, rel_tol=1e-12):
        raise ValueError('log score reconciliation failed')
    # Keep roundoff visible, rather than clipping probabilities or scores.
    return dict(expected_log_loss=expected, observed_entropy=entropy,
                excess_log_loss=excess)


def weighted_score(scores, weights):
    weights = tuple(F(w) for w in weights)
    if len(scores) != len(weights) or min(weights, default=F(-1)) < 0 or sum(weights) != 1:
        raise ValueError('matching nonnegative normalized weights required')
    return {key: POS_INF if any(w and score[key] == POS_INF for score, w in zip(scores, weights))
            else math.fsum(float(w) * score[key] for score, w in zip(scores, weights) if w)
            for key in COMPONENTS}


def difference(a, b):
    if a == b == POS_INF:
        return UNDEFINED
    if a == POS_INF:
        return POS_INF
    if b == POS_INF:
        return NEG_INF
    return a - b


def evaluate(path):
    brier, rolling = brier_evaluate(path), rolling_evaluate(path)
    if brier['forecast_report_hash'] != _hash(rolling):
        raise ValueError('matching forecast provenance required')
    indexed = _endpoint_index(brier['endpoints'])
    expected_pairs = _endpoint_index(rolling['by_horizon']['1']['endpoints'])
    if set(indexed) != set(expected_pairs):
        raise ValueError('identical origin and target endpoint pairs required')
    origins = {r['origin_month']: r for r in rolling['origins']}
    if len(origins) != len(rolling['origins']) or set(origins) != {k[0] for k in indexed}:
        raise ValueError('identical unique forecast origins required')
    records = []
    for key, endpoint in sorted(indexed.items()):
        matrices = dict(origins[key[0]]['matrices'], online_blend=endpoint['online_blend_prediction']['transition_matrix'])
        weights = dict(zip(WEIGHTINGS, [(F(1, 3),) * 3, endpoint['origin_stock_weights'],
                                       endpoint['realized_core_origin_weights']]))
        models = {}
        for method in METHODS:
            matrix = matrices[method]
            if len(matrix) != 3:
                raise ValueError('three transition rows required')
            states = {s: log_decomposition(tuple(map(F, matrix[i])), tuple(map(F, endpoint['observed_transition_rows'][i])))
                      for i, s in enumerate('EUN')}
            models[method] = dict(by_state=states, **{w: weighted_score(list(states.values()), values)
                                                    for w, values in weights.items()})
        records.append(dict(origin_month=key[0], target_month=key[1], models=models,
                            transition_matrices=matrices, observed_transition_rows=endpoint['observed_transition_rows'],
                            weights={w: [str(x) for x in values] for w, values in weights.items()},
                            realized_core_mass_thousands=endpoint['realized_core_mass_thousands'],
                            online_blend_prediction=endpoint['online_blend_prediction']))
    n = len(records)
    summary = {w: {m: weighted_score([r['models'][m][w] for r in records], [F(1, n)] * n)
                   for m in METHODS} for w in WEIGHTINGS}
    masses = [F(r['realized_core_mass_thousands']) for r in records]
    if any(m <= 0 for m in masses):
        raise ValueError('positive core masses required')
    pooled = {m: weighted_score([r['models'][m][WEIGHTINGS[2]] for r in records],
                               [v / sum(masses) for v in masses]) for m in METHODS}
    comparisons = {}
    for w in WEIGHTINGS:
        comparisons[w] = {}
        for m in METHODS[:-1]:
            deltas = [difference(r['models']['online_blend'][w]['excess_log_loss'],
                                 r['models'][m][w]['excess_log_loss']) for r in records]
            comparisons[w][m] = dict(mean_excess_log_loss_difference=difference(
                summary[w]['online_blend']['excess_log_loss'], summary[w][m]['excess_log_loss']),
                endpoint_differences=[dict(origin_month=r['origin_month'], target_month=r['target_month'],
                                           excess_log_loss_difference=d) for r, d in zip(records, deltas)],
                wins=sum(d == NEG_INF or isinstance(d, (int, float)) and d < -1e-12 for d in deltas),
                numerically_indistinguishable=sum(isinstance(d, (int, float)) and abs(d) <= 1e-12 for d in deltas),
                losses=sum(d == POS_INF or isinstance(d, (int, float)) and d > 1e-12 for d in deltas),
                undefined=sum(d == UNDEFINED for d in deltas))
    return dict(schema='institutional-lab/online-blend-log-score/v1',
                forecast_report_hash=_hash(rolling), brier_report_hash=_hash(brier),
                endpoint_count=n, methods=list(METHODS), endpoints=records, summary=summary,
                pooled_realized_core_weighted_summary=pooled, online_blend_vs_baselines=comparisons,
                pooled_online_blend_minus_baseline_excess_log_loss={m: difference(
                    pooled['online_blend']['excess_log_loss'], pooled[m]['excess_log_loss']) for m in METHODS[:-1]},
                units='nats', numerical_tolerance=1e-12,
                evaluation_role='matched_inspected_development_log_score_diagnostic',
                held_out_validation_established=False, whole_society_validated=False,
                limitations=[
                    'Frozen forecasts, unchanged training objective, no smoothing, no refitting or metric selection. All original Brier comparisons remain valid for their estimand.',
                    'Natural logarithms use floating arithmetic; tiny signed roundoff is retained. Absolute paired differences at most 1e-12 are numerically indistinguishable, not exact ties; this heuristic tolerance is not a rigorous error bound. Positive observed mass at zero predicted probability gives positive_infinity; zero observed mass contributes zero.',
                    'Equal-month and pooled realized-core summaries are different estimands. Realized core weights are retrospective outcome-dependent weights, not prediction inputs or precision weights.',
                    'Revised rounded seasonally adjusted aggregate survey flows, not individual histories. The observed entropy is algebraic, not estimated irreducible population uncertainty.',
                    'Inspected development sample, dependent endpoints and overlapping training. No fresh holdout, historical real-time forecasting, IID inference, calibration, demographic fairness, causal effect or whole-society validation.',
                    'Identity is a transition baseline. Infinite transition log loss does not invalidate persistence as a stock forecast. No universal model superiority follows from score-choice sensitivity.',
                ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output, empirical = args.output.resolve(), ROOT.parent.resolve()
    if output == empirical or empirical in output.parents:
        parser.error('output must be outside empirical input tree')
    if output.exists():
        parser.error('refusing to overwrite an existing report')
    try:
        proof = verify_sources()
        path = ROOT / 'sources/monthly.csv'
        result = evaluate(path)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    result['source_verification'] = dict(labor=proof, external_source_authentication=False)
    result['labor_csv_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=1, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
