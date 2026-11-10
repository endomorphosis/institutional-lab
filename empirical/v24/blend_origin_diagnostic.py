"""Disaggregate frozen matched Brier scores by labor origin state."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from empirical.v24.online_blend_brier import BASELINES, METHODS, evaluate
from institutional_lab.empirical_exit_game import _hash, _jsonable

STATES = ('E', 'U', 'N')


def summarize(report):
    """Equal-endpoint means and paired differences; no model is refitted."""
    records = report['endpoints']
    if not records:
        raise ValueError('at least one endpoint required')
    pairs = [(r['origin_month'], r['target_month']) for r in records]
    if len(set(pairs)) != len(pairs) or len({a for a, _ in pairs}) != len(pairs):
        raise ValueError('unique endpoint pairs and origins required')
    records = sorted(records, key=lambda r: (r['origin_month'], r['target_month']))
    by_origin = {}
    for state in STATES:
        scores = {m: [F(r['models'][m]['by_state'][state]['excess_brier'])
                      for r in records] for m in METHODS}
        comparisons = {}
        for baseline in BASELINES:
            deltas = [a - b for a, b in zip(scores['online_blend'], scores[baseline])]
            comparisons[baseline] = dict(
                mean_difference=sum(deltas) / len(deltas),
                wins=sum(d < 0 for d in deltas), ties=sum(d == 0 for d in deltas),
                losses=sum(d > 0 for d in deltas),
                endpoint_differences=[dict(origin_month=r['origin_month'],
                                           target_month=r['target_month'], difference=d)
                                      for r, d in zip(records, deltas)])
        by_origin[state] = dict(
            mean_excess_brier={m: sum(scores[m]) / len(records) for m in METHODS},
            online_blend_vs_baselines=comparisons)
    # Contributions use the same within-endpoint weights and endpoint aggregation
    # as the matched report; they are not independent within-state scores.
    contributions = {}
    for name, weight_key, pooled in (
        ('equal_row_mean', None, False),
        ('origin_stock_weighted_mean', 'origin_stock_weights', False),
        ('realized_core_origin_weighted_mean', 'realized_core_origin_weights', False),
        ('pooled_realized_core', 'realized_core_origin_weights', True),
    ):
        endpoint_mass = [F(r['realized_core_mass_thousands']) if pooled else F(1) for r in records]
        if any(w <= 0 for w in endpoint_mass):
            raise ValueError('positive endpoint weights required')
        weights = [[F(1, 3)] * 3 if weight_key is None else
                   list(map(F, r[weight_key])) for r in records]
        if any(len(w) != 3 or any(x < 0 for x in w) or sum(w) != 1 for w in weights):
            raise ValueError('three nonnegative origin weights summing to one required')
        contributions[name] = {}
        for baseline in BASELINES:
            contributions[name][baseline] = {
                state: sum(endpoint_mass[i] * weights[i][j] *
                           (F(r['models']['online_blend']['by_state'][state]['excess_brier']) -
                            F(r['models'][baseline]['by_state'][state]['excess_brier']))
                           for i, r in enumerate(records)) / sum(endpoint_mass)
                for j, state in enumerate(STATES)}
            expected = (report['pooled_online_blend_minus_baseline_excess_brier'][baseline]
                        if pooled else
                        report['online_blend_vs_baselines'][name][baseline]['mean_excess_brier_difference'])
            if sum(contributions[name][baseline].values()) != F(expected):
                raise ValueError('state contributions disagree with matched paired difference')
    return _jsonable(dict(
        schema='institutional-lab/blend-origin-diagnostic/v1',
        matched_report_hash=_hash(report), endpoint_count=len(records), by_origin=by_origin,
        weighted_state_contributions=contributions,
        evaluation_role='frozen_prediction_equal_endpoint_origin_state_disaggregation',
        held_out_validation_established=False, whole_society_validated=False,
        limitations=[
            'Each origin state receives a separate equal-endpoint mean; no predictions are refitted and no retrospective state weights enter prediction.',
            'Weighted contributions sum to each matched paired difference; they combine state-specific errors with varying endpoint weights, and are not separate within-state averages.',
            'E, U and N are aggregate labor states, not demographic groups or individual histories. Disaggregation does not establish demographic fairness.',
            'The observed rows are revised, rounded and seasonally adjusted survey aggregates; endpoints and training histories are dependent and already inspected.',
            'Differences and counts are descriptive, not independent trials, confidence intervals, significance tests, causal effects, new holdout validation or Lean proofs.'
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
        result = summarize(evaluate(path))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    result['source_verification'] = dict(labor=proof, external_source_authentication=False)
    result['labor_csv_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=1, allow_nan=False) + '\n')


if __name__ == '__main__':
    main()
