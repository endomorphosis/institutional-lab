"""Compare frozen forecast errors on identical lagged-probability bin memberships."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from empirical.v24.blend_reliability_bins import _bin_index, _bin_summary
from empirical.v24.blend_residual_diagnostic import STATES, _matrix, summarize as validate_residuals
from empirical.v24.online_blend_brier import BASELINES, METHODS, evaluate as matched_evaluate
from empirical.v24.rolling_share_forecast import evaluate as forecast_evaluate
from institutional_lab.empirical_exit_game import _hash, _jsonable


def _paired_summary(deltas, total_count):
    """Exact bin statistics; total_count is the full cell denominator."""
    if type(total_count) is not int or total_count <= 0 or len(deltas) > total_count:
        raise ValueError('positive full sample count covering the bin required')
    if any(type(d) not in (int, F) for d in deltas):
        raise ValueError('exact paired differences required')
    count = len(deltas)
    return dict(mean_paired_squared_residual_difference=sum(deltas, F(0)) / count if count else None,
                contribution_to_full_sample_difference=sum(deltas, F(0)) / total_count,
                blend_lower_months=sum(d < 0 for d in deltas),
                tied_months=sum(d == 0 for d in deltas),
                blend_higher_months=sum(d > 0 for d in deltas))


def summarize(matched, forecasts):
    """Partition each cell by lagged prediction, never by a competitor or outcome."""
    residual = validate_residuals(matched, forecasts)
    origins = {r['origin_month']: r for r in forecasts['origins']}
    records = []
    for endpoint in sorted(matched['endpoints'], key=lambda r: (r['origin_month'], r['target_month'])):
        matrices = {m: _matrix(origins[endpoint['origin_month']]['matrices'][m]) for m in BASELINES}
        matrices['online_blend'] = _matrix(endpoint['online_blend_prediction']['transition_matrix'])
        records.append((dict(origin_month=endpoint['origin_month'], target_month=endpoint['target_month']),
                        matrices, _matrix(endpoint['observed_transition_rows'])))
    n = len(records)
    cells = {}
    for i, state in enumerate(STATES):
        cells[state] = {}
        for j, destination in enumerate(STATES):
            bins = []
            for k in range(10):
                selected = [(pair, matrices, actual) for pair, matrices, actual in records
                            if _bin_index(matrices['lagged'][i][j]) == k]
                count = len(selected)
                models = {m: _bin_summary(k, [(matrices[m][i][j], actual[i][j])
                                             for _, matrices, actual in selected]) for m in METHODS}
                # Bounds describe the common reference, not each model's prediction.
                models = {m: {key: value for key, value in summary.items()
                              if key not in ('lower', 'upper', 'upper_inclusive', 'count')}
                          for m, summary in models.items()}
                comparisons = {}
                for baseline in BASELINES:
                    deltas = [(matrices['online_blend'][i][j] - actual[i][j])**2 -
                              (matrices[baseline][i][j] - actual[i][j])**2
                              for _, matrices, actual in selected]
                    mean = sum(deltas, F(0)) / count if count else None
                    if count and mean != models['online_blend']['mean_squared_residual'] - models[baseline]['mean_squared_residual']:
                        raise ValueError('paired loss and model means disagree')
                    comparisons[baseline] = _paired_summary(deltas, n)
                bins.append(dict(lower=F(k, 10), upper=F(k+1, 10), upper_inclusive=k == 9,
                                 count=count, endpoints=[pair for pair, _, _ in selected],
                                 models=models, online_blend_minus_baselines=comparisons))
            if sum(b['count'] for b in bins) != n:
                raise ValueError('reference partition does not cover each endpoint once')
            for method in METHODS:
                mean = sum(b['count'] * b['models'][method]['mean_squared_residual']
                           for b in bins if b['count']) / n
                if mean != F(residual['by_origin'][state]['models'][method]['by_destination'][destination]['mean_squared_residual']):
                    raise ValueError('reference-bin losses disagree with unbinned losses')
            totals = {}
            for baseline in BASELINES:
                total = sum(b['online_blend_minus_baselines'][baseline]['contribution_to_full_sample_difference'] for b in bins)
                expected = F(residual['by_origin'][state]['online_blend_minus_baselines'][baseline]['by_destination'][destination]['mean_squared_residual'])
                if total != expected:
                    raise ValueError('paired contributions disagree with unbinned comparison')
                totals[baseline] = total
            cells[state][destination] = dict(bins=bins, full_sample_paired_differences=totals)
    return _jsonable(dict(schema='institutional-lab/blend-reference-bins/v1',
        matched_report_hash=_hash(matched), forecast_report_hash=_hash(forecasts),
        residual_report_hash=_hash(residual), states=STATES, methods=METHODS, endpoint_count=n,
        reference_method='lagged', bin_rule='lagged cell probability: [0,.1), ... [.9,1]',
        cells=cells, evaluation_role='retrospective_common_reference_bin_paired_loss_description',
        held_out_validation_established=False, whole_society_validated=False,
        limitations=[
            'All methods share identical months within a cell and reference bin. Partitions differ between cells.',
            'Reference and bins were chosen after sample inspection. This is reference-conditioned error comparison, not each model\'s reliability diagram.',
            'Negative paired differences favor the blend; exact zero is a tie. Months are equally weighted; empty-bin means are null and contributions are zero.',
            'Revised, rounded, seasonally adjusted aggregate survey flows and reused training histories are dependent. Small bins are unstable; outside-universe flows are excluded.',
            'No independent holdout, individual calibration, demographic fairness, significance, confidence interval, causal effect, whole-society validity or Lean proof is established. Local hashes do not authenticate sources externally.'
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
