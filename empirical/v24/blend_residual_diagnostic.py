"""Exact signed destination residuals for frozen monthly transition forecasts."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re

from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from empirical.v24.online_blend_brier import BASELINES, METHODS, evaluate as matched_evaluate
from empirical.v24.rolling_share_forecast import evaluate as forecast_evaluate
from empirical.v24.transition_brier_diagnostic import brier_decomposition
from institutional_lab.cohort_share_forecast import _distribution
from institutional_lab.empirical_exit_game import _hash, _jsonable

STATES = ('E', 'U', 'N')
COMPONENTS = ('mean_squared_residual', 'squared_mean_residual',
              'mean_centered_squared_residual')


def _fraction(value):
    if type(value) is str:
        if re.fullmatch(r'[+-]?[0-9]{1,39}(?:/[0-9]{1,39})?', value) is None:
            raise ValueError('bounded exact fraction text required')
        try:
            value = F(value)
        except (ValueError, ZeroDivisionError) as error:
            raise ValueError('valid exact fraction required') from error
    if type(value) not in (int, F):
        raise ValueError('exact integer, Fraction or fraction text required')
    value = F(value)
    if max(abs(value.numerator).bit_length(), value.denominator.bit_length()) > 128:
        raise ValueError('exact fraction exceeds 128-bit input budget')
    return value


def _matrix(values):
    if type(values) not in (list, tuple) or len(values) != 3:
        raise ValueError('three normalized transition rows required')
    rows = []
    for row in values:
        if type(row) not in (list, tuple) or len(row) != 3:
            raise ValueError('three exact destination probabilities required')
        rows.append(_distribution([_fraction(value) for value in row]))
    return tuple(rows)


def _index(records):
    if not records:
        raise ValueError('nonempty endpoint records required')
    pairs = [(r['origin_month'], r['target_month']) for r in records]
    if (len(set(pairs)) != len(pairs) or
            len({a for a, _ in pairs}) != len(pairs) or
            len({b for _, b in pairs}) != len(pairs)):
        raise ValueError('unique endpoint pairs, origins and targets required')
    return dict(zip(pairs, records))


def _cell(predicted, observed):
    """Finite equal-month identity, not a statistical bias/variance estimator."""
    residuals = [p - q for p, q in zip(predicted, observed)]
    n = len(residuals)
    mean = sum(residuals) / n
    mse = sum(r * r for r in residuals) / n
    centered = sum((r - mean) ** 2 for r in residuals) / n
    if mse != mean * mean + centered:
        raise ValueError('residual decomposition failed')
    return dict(mean_prediction=sum(predicted) / n,
                mean_observation=sum(observed) / n,
                mean_signed_residual=mean,
                mean_squared_residual=mse,
                squared_mean_residual=mean * mean,
                mean_centered_squared_residual=centered,
                positive_months=sum(r > 0 for r in residuals),
                zero_months=sum(r == 0 for r in residuals),
                negative_months=sum(r < 0 for r in residuals))


def summarize(matched, forecasts):
    """Join all one-month endpoints exactly; never refit or select predictions."""
    if matched['forecast_report_hash'] != _hash(forecasts):
        raise ValueError('matching frozen forecast provenance required')
    if tuple(forecasts['states']) != STATES or tuple(matched['methods']) != METHODS:
        raise ValueError('matching state and method order required')
    matched_index = _index(matched['endpoints'])
    forecast_index = _index(forecasts['by_horizon']['1']['endpoints'])
    if set(matched_index) != set(forecast_index):
        raise ValueError('identical origin and target endpoint pairs required')
    origins = forecasts['origins']
    origin_index = {r['origin_month']: r for r in origins}
    if (len(origin_index) != len(origins) or
            set(origin_index) != {a for a, _ in matched_index}):
        raise ValueError('exactly one frozen matrix record per endpoint origin required')
    if matched['endpoint_count'] != len(matched_index):
        raise ValueError('endpoint count disagrees with records')

    records = []
    for pair in sorted(matched_index):
        endpoint = matched_index[pair]
        actual = _matrix(endpoint['observed_transition_rows'])
        matrices = {m: _matrix(origin_index[pair[0]]['matrices'][m]) for m in BASELINES}
        matrices['online_blend'] = _matrix(endpoint['online_blend_prediction']['transition_matrix'])
        alpha = _fraction(endpoint['online_blend_prediction']['lagged_weight'])
        if not 0 <= alpha <= 1 or (1000 * alpha).denominator != 1:
            raise ValueError('lagged weight must be on the frozen convex 0.001 grid')
        expected_blend = tuple(tuple((1 - alpha) * p + alpha * l for p, l in zip(pr, lr))
                               for pr, lr in zip(matrices['expanding_pooled'], matrices['lagged']))
        if matrices['online_blend'] != expected_blend:
            raise ValueError('online matrix disagrees with frozen blend weight and baseline matrices')
        residuals = {}
        for method in METHODS:
            matrix = matrices[method]
            residuals[method] = tuple(tuple(p - q for p, q in zip(pr, qr))
                                      for pr, qr in zip(matrix, actual))
            for i, state in enumerate(STATES):
                score = brier_decomposition(matrix[i], actual[i])
                recorded = endpoint['models'][method]['by_state'][state]
                if any(score[k] != F(recorded[k]) for k in score):
                    raise ValueError('frozen matrix and observed row disagree with matched Brier scores')
                if sum(residuals[method][i]) != 0:
                    raise ValueError('normalized-row signed residuals must sum to zero')
        records.append(dict(origin_month=pair[0], target_month=pair[1],
                            observed_transition_rows=actual, matrices=matrices,
                            signed_residuals=residuals))

    by_origin = {}
    for i, state in enumerate(STATES):
        models = {}
        for method in METHODS:
            cells = {
                destination: _cell([r['matrices'][method][i][j] for r in records],
                                   [r['observed_transition_rows'][i][j] for r in records])
                for j, destination in enumerate(STATES)}
            totals = {k: sum(c[k] for c in cells.values()) for k in COMPONENTS}
            expected = sum(F(r['models'][method]['by_state'][state]['excess_brier'])
                           for r in matched_index.values()) / len(records)
            if (totals['mean_squared_residual'] != expected or
                    totals['mean_squared_residual'] != totals['squared_mean_residual'] +
                    totals['mean_centered_squared_residual']):
                raise ValueError('destination components disagree with origin mean excess Brier')
            models[method] = dict(by_destination=cells, row_totals=totals)
        comparisons = {}
        for baseline in BASELINES:
            comparisons[baseline] = dict(
                by_destination={d: {k: models['online_blend']['by_destination'][d][k] -
                                    models[baseline]['by_destination'][d][k] for k in COMPONENTS}
                                for d in STATES},
                row_totals={k: models['online_blend']['row_totals'][k] -
                            models[baseline]['row_totals'][k] for k in COMPONENTS})
        by_origin[state] = dict(models=models, online_blend_minus_baselines=comparisons)

    # Preserve the equal-month, equal-origin estimand of the existing training
    # objective. Averaging signed residuals across destinations would be zero
    # by construction, so it is deliberately not reported as an accuracy score.
    equal_row = {m: {k: sum(by_origin[s]['models'][m]['row_totals'][k]
                           for s in STATES) / 3 for k in COMPONENTS} for m in METHODS}
    for method in METHODS:
        if equal_row[method]['mean_squared_residual'] != F(
                matched['summary']['equal_row_mean'][method]['excess_brier']):
            raise ValueError('residual components disagree with matched equal-row summary')
    # Endpoint residuals remain inspectable without duplicating frozen matrices
    # that are already preserved in the two hashed upstream reports.
    endpoint_residuals = [{k: r[k] for k in ('origin_month', 'target_month', 'signed_residuals')}
                          for r in records]
    return _jsonable(dict(
        schema='institutional-lab/blend-residual-diagnostic/v1',
        matched_report_hash=_hash(matched), forecast_report_hash=_hash(forecasts),
        states=STATES, methods=METHODS, endpoint_count=len(records),
        endpoints=endpoint_residuals, by_origin=by_origin,
        equal_row_mean_components=equal_row,
        residual_sign='predicted_minus_observed',
        residual_units='probability; multiply signed residuals by 100 for percentage points',
        component_units='squared probability; destination components sum without division by three',
        evaluation_role='frozen_prediction_equal_month_destination_residual_decomposition',
        held_out_validation_established=False, whole_society_validated=False,
        limitations=[
            'Each destination uses the same equally weighted months. Mean squared residual equals squared mean residual plus mean centered squared residual, with denominator n, not n-1.',
            'Mean signed residual describes average overprediction or underprediction in this sample. Opposite errors can cancel across months; signed residuals across destinations always sum to zero for normalized rows. Neither cancellation establishes calibration.',
            'Centered residual variation is a finite descriptive identity, not sampling variance, forecast uncertainty, irreducible error or a confidence interval. Squared mean residual is not the statistical bias of a model estimator.',
            'All four methods and all origin/destination cells are retained without refitting or choosing a favorable subset. No mean residual is applied as a retrospective prediction correction.',
            'E, U and N are aggregate labor states, not demographic groups or individual histories; this is not a demographic fairness assessment or individual calibration test.',
            'The flows are revised, rounded and seasonally adjusted aggregate survey estimates excluding outside-universe movements. The 24 development endpoints and reused training histories are dependent and already inspected.',
            'There is no IID inference, new holdout, historical real-time validation, causal institutional conclusion, whole-society validation or Lean proof. Hash checks verify local provenance, not external source authenticity.'
        ]))


def evaluate(path):
    return summarize(matched_evaluate(path), forecast_evaluate(path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    empirical = ROOT.parent.resolve()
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
