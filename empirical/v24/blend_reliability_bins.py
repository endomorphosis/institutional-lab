"""Describe frozen transition residuals in fixed forecast-probability bins."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from empirical.v24.blend_residual_diagnostic import STATES, _matrix, summarize as validate_residuals
from empirical.v24.online_blend_brier import BASELINES, METHODS, evaluate as matched_evaluate
from empirical.v24.rolling_share_forecast import evaluate as forecast_evaluate
from institutional_lab.empirical_exit_game import _hash, _jsonable


def _bin_index(probability):
    if not 0 <= probability <= 1:
        raise ValueError('probability outside [0,1]')
    return min(9, (10 * probability).numerator // (10 * probability).denominator)


def _bin_summary(index, pairs):
    count = len(pairs)
    item = dict(lower=F(index, 10), upper=F(index + 1, 10),
                upper_inclusive=(index == 9), count=count,
                mean_prediction=None, mean_observed_share=None,
                mean_signed_residual=None, mean_squared_residual=None,
                mean_centered_residual_square=None)
    if count:
        ps, qs = zip(*pairs)
        errors = [p - q for p, q in pairs]
        mean = sum(errors) / count
        item.update(mean_prediction=sum(ps) / count, mean_observed_share=sum(qs) / count,
                    mean_signed_residual=mean,
                    mean_squared_residual=sum(e * e for e in errors) / count,
                    mean_centered_residual_square=sum((e - mean) ** 2 for e in errors) / count)
    return item


def summarize(matched, forecasts):
    """Use fixed bins on the same validated predictions; do not refit models."""
    residual = validate_residuals(matched, forecasts)
    origins = {r['origin_month']: r for r in forecasts['origins']}
    cells = {s: {d: {m: [[] for _ in range(10)] for m in METHODS}
                  for d in STATES} for s in STATES}
    for endpoint in sorted(matched['endpoints'], key=lambda r: (r['origin_month'], r['target_month'])):
        actual = _matrix(endpoint['observed_transition_rows'])
        origin = origins[endpoint['origin_month']]
        matrices = {m: _matrix(origin['matrices'][m]) for m in BASELINES}
        matrices['online_blend'] = _matrix(endpoint['online_blend_prediction']['transition_matrix'])
        for i, state in enumerate(STATES):
            for j, destination in enumerate(STATES):
                for method in METHODS:
                    p, q = matrices[method][i][j], actual[i][j]
                    index = _bin_index(p)
                    cells[state][destination][method][index].append((p, q))
    result = {}
    n = residual['endpoint_count']
    for state in STATES:
        result[state] = {}
        for destination in STATES:
            result[state][destination] = {}
            for method in METHODS:
                bins = [_bin_summary(i, pairs) for i, pairs in
                        enumerate(cells[state][destination][method])]
                if sum(b['count'] for b in bins) != n:
                    raise ValueError('each cell must include every endpoint exactly once')
                between = sum(b['count'] * b['mean_signed_residual']**2 for b in bins if b['count']) / n
                within = sum(b['count'] * b['mean_centered_residual_square'] for b in bins if b['count']) / n
                mse = sum(b['count'] * b['mean_squared_residual'] for b in bins if b['count']) / n
                expected = F(residual['by_origin'][state]['models'][method]['by_destination'][destination]['mean_squared_residual'])
                if mse != between + within or mse != expected:
                    raise ValueError('binned residual components disagree with unbinned cell score')
                result[state][destination][method] = dict(bins=bins, mean_squared_residual=mse,
                    weighted_squared_bin_mean_residual=between, weighted_within_bin_residual_variation=within)
    return _jsonable(dict(
        schema='institutional-lab/blend-reliability-bins/v1',
        matched_report_hash=_hash(matched), forecast_report_hash=_hash(forecasts),
        residual_report_hash=_hash(residual), endpoint_count=n, states=STATES, methods=METHODS,
        bin_rule='fixed [0,.1), ... [.9,1], applied separately to each cell and method',
        cells=result, evaluation_role='retrospective_frozen_prediction_equal_month_binned_residual_description',
        held_out_validation_established=False, whole_society_validated=False,
        limitations=[
          'Bins and sample are retrospectively inspected. All four methods and nine cells are shown; predictions and training histories remain frozen.',
          'Within each cell and method, equal months are binned by predicted probability; bins differ across methods. Empty bins have null statistics, and small bins are unstable.',
          'Observed shares are normalized revised, rounded and seasonally adjusted aggregate survey flows, not Bernoulli outcomes or individual probabilities; outside-universe movements are excluded.',
          'The exact identity is mean squared residual = weighted squared bin mean residual + weighted within-bin residual variation. It is not the standard reliability-resolution-uncertainty decomposition or a calibration test.',
          'Comparing bin means can hide within-bin variation and does not establish statistical calibration, independent validation, significance, confidence intervals, demographic fairness, causality, whole-society validity or Lean proof.',
          'The 24 endpoints and reused histories are dependent and already inspected; local hashes do not authenticate sources externally.'
        ]))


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
        result = summarize(matched_evaluate(path), forecast_evaluate(path))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    result['source_verification'] = dict(labor=proof, external_source_authentication=False)
    result['labor_csv_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=1, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
