"""Frozen-prediction leave-one-endpoint sensitivity for matched Brier scores."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from empirical.v24.online_blend_brier import BASELINES, WEIGHTINGS, evaluate
from institutional_lab.empirical_exit_game import _hash, _jsonable


def _sign(value):
    return 'blend_better' if value < 0 else 'baseline_better' if value > 0 else 'tie'


def summarize(report):
    """Omit one evaluation endpoint at a time without refitting any prediction."""
    records = report['endpoints']
    if len(records) < 2:
        raise ValueError('at least two endpoints required')
    pairs = [(r['origin_month'], r['target_month']) for r in records]
    if len(set(pairs)) != len(pairs) or len({a for a, _ in pairs}) != len(pairs):
        raise ValueError('unique endpoint pairs and origins required')
    records = sorted(records, key=lambda r: (r['origin_month'], r['target_month']))
    comparisons = {}
    for weighting in (*WEIGHTINGS, 'pooled_realized_core'):
        row_weighting = ('realized_core_origin_weighted_mean'
                         if weighting == 'pooled_realized_core' else weighting)
        mass = [F(r['realized_core_mass_thousands']) if weighting == 'pooled_realized_core'
                else F(1) for r in records]
        if any(w <= 0 for w in mass):
            raise ValueError('positive endpoint weights required')
        comparisons[weighting] = {}
        for baseline in BASELINES:
            deltas = [F(r['models']['online_blend'][row_weighting]['excess_brier']) -
                      F(r['models'][baseline][row_weighting]['excess_brier']) for r in records]
            weighted = [w * d for w, d in zip(mass, deltas)]
            numerator, denominator = sum(weighted), sum(mass)
            full = numerator / denominator
            omissions = [dict(origin_month=r['origin_month'], target_month=r['target_month'],
                              omitted_endpoint_difference=d,
                              remaining_difference=(numerator - wd) / (denominator - w))
                         for r, d, wd, w in zip(records, deltas, weighted, mass)]
            values = [o['remaining_difference'] for o in omissions]
            comparisons[weighting][baseline] = dict(
                full_difference=full, full_direction=_sign(full), omissions=omissions,
                minimum_remaining_difference=min(values), maximum_remaining_difference=max(values),
                remaining_direction_counts={s: sum(_sign(v) == s for v in values)
                                            for s in ('blend_better', 'tie', 'baseline_better')},
                direction_changes=sum(_sign(v) != _sign(full) for v in values))
    return _jsonable(dict(
        schema='institutional-lab/blend-influence-development/v1',
        matched_report_hash=_hash(report), endpoint_count=len(records), comparisons=comparisons,
        evaluation_role='frozen_prediction_leave_one_evaluation_endpoint_sensitivity',
        held_out_validation_established=False, whole_society_validated=False,
        limitations=[
            'Omission removes one endpoint only from the evaluation summary; all fitted predictions and training histories remain frozen. It is not leave-one-out refitting or cross-validation.',
            'Pooled core weights are target-month realized flow masses; the other summaries weight months equally. Omissions change the evaluation population and use dependent, revised and rounded aggregate survey estimates.',
            'Direction changes and ranges are descriptive influence diagnostics, not confidence intervals, significance tests, independent trials, causal effects, new empirical validation or Lean proofs.',
            'The model and data were already inspected. This is neither a pristine holdout nor evidence of whole-society validity.'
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
