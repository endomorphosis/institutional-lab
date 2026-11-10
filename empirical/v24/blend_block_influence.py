"""Frozen-prediction sensitivity to omitting contiguous evaluation-month blocks."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re

from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from empirical.v24.blend_influence_diagnostic import _sign
from empirical.v24.online_blend_brier import BASELINES, WEIGHTINGS, evaluate
from institutional_lab.empirical_exit_game import _hash, _jsonable

BLOCK_LENGTHS = (1, 3, 6, 12)
ALL_WEIGHTINGS = (*WEIGHTINGS, 'pooled_realized_core')


def _month(value):
    if not isinstance(value, str) or re.fullmatch(r'[0-9]{4}-[0-9]{2}', value) is None:
        raise ValueError('calendar months must use YYYY-MM')
    year, month = map(int, value.split('-'))
    if not 1 <= year <= 9999 or not 1 <= month <= 12:
        raise ValueError('valid calendar year and month required')
    return year * 12 + month - 1


def _exact(value):
    if type(value) not in (int, F, str):
        raise ValueError('exact rational values required, not booleans or floats')
    try:
        return F(value)
    except (ValueError, ZeroDivisionError) as error:
        raise ValueError('finite exact rational values required') from error


def summarize(report, block_lengths=BLOCK_LENGTHS):
    """Remove every requested-length calendar block from scoring, never training.

    Endpoint excess-Brier scores and matched paired aggregates are inputs. This
    checks their consistency, not the empirical truth of their observations.
    """
    records = report['endpoints']
    n = len(records)
    if n < 2:
        raise ValueError('at least two evaluation endpoints required')
    if 'endpoint_count' in report and (type(report['endpoint_count']) is not int or report['endpoint_count'] != n):
        raise ValueError('declared endpoint count must match the endpoint list')
    if not isinstance(block_lengths, (tuple, list)) or not block_lengths:
        raise ValueError('nonempty block lengths required')
    if any(type(k) is not int or not 1 <= k < n for k in block_lengths):
        raise ValueError('each block length must be an integer from one to n minus one')
    if len(set(block_lengths)) != len(block_lengths):
        raise ValueError('distinct block lengths required')
    lengths = sorted(block_lengths)
    indexed = []
    for record in records:
        origin, target = _month(record['origin_month']), _month(record['target_month'])
        if target != origin + 1:
            raise ValueError('each target must immediately follow its origin month')
        indexed.append((target, record))
    indexed.sort(key=lambda pair: pair[0])
    if any(b[0] != a[0] + 1 for a, b in zip(indexed, indexed[1:])):
        raise ValueError('unique consecutive calendar endpoints required; no gaps')
    records = [record for _, record in indexed]
    pairs = [dict(origin_month=r['origin_month'], target_month=r['target_month'])
             for r in records]
    core_mass = [_exact(r['realized_core_mass_thousands']) for r in records]
    if any(w <= 0 for w in core_mass):
        raise ValueError('positive realized core masses required')
    comparisons = {}
    for weighting in ALL_WEIGHTINGS:
        pooled = weighting == 'pooled_realized_core'
        row = 'realized_core_origin_weighted_mean' if pooled else weighting
        mass = core_mass if pooled else [F(1)] * n
        scores = {m: [_exact(r['models'][m][row]['excess_brier']) for r in records]
                  for m in (*BASELINES, 'online_blend')}
        if any(not 0 <= score <= 2 for values in scores.values() for score in values):
            raise ValueError('excess Brier scores must lie between zero and two')
        denominator = sum(mass, F(0))
        comparisons[weighting] = {}
        for baseline in BASELINES:
            deltas = [a - b for a, b in zip(scores['online_blend'], scores[baseline])]
            weighted = [w * d for w, d in zip(mass, deltas)]
            numerator = sum(weighted, F(0))
            full = numerator / denominator
            expected = (report['pooled_online_blend_minus_baseline_excess_brier'][baseline]
                        if pooled else report['online_blend_vs_baselines'][weighting][baseline]
                        ['mean_excess_brier_difference'])
            if full != _exact(expected):
                raise ValueError('endpoint scores disagree with matched paired aggregate')
            by_length = {}
            for length in lengths:
                omissions = []
                for start in range(n - length + 1):
                    stop = start + length
                    omitted_mass = sum(mass[start:stop], F(0))
                    omitted_numerator = sum(weighted[start:stop], F(0))
                    retained_mass = denominator - omitted_mass
                    retained_numerator = numerator - omitted_numerator
                    remaining = retained_numerator / retained_mass
                    omitted_contribution = omitted_numerator / denominator
                    retained_contribution = retained_numerator / denominator
                    if omitted_contribution + retained_contribution != full:
                        raise ValueError('block contributions do not reconcile')
                    omissions.append(dict(
                        first_omitted_target_month=pairs[start]['target_month'],
                        last_omitted_target_month=pairs[stop - 1]['target_month'],
                        omitted_endpoints=pairs[start:stop],
                        omitted_endpoint_count=length, retained_endpoint_count=n - length,
                        omitted_evaluation_weight=omitted_mass,
                        retained_evaluation_weight=retained_mass,
                        omitted_difference=omitted_numerator / omitted_mass,
                        remaining_difference=remaining, remaining_direction=_sign(remaining),
                        omitted_contribution_to_full_difference=omitted_contribution,
                        retained_contribution_to_full_difference=retained_contribution))
                values = [o['remaining_difference'] for o in omissions]
                by_length[str(length)] = dict(
                    block_length=length, block_count=len(omissions), omissions=omissions,
                    minimum_remaining_difference=min(values), maximum_remaining_difference=max(values),
                    remaining_direction_counts={s: sum(_sign(v) == s for v in values)
                                                for s in ('blend_better', 'tie', 'baseline_better')},
                    direction_changes=sum(_sign(v) != _sign(full) for v in values))
            comparisons[weighting][baseline] = dict(
                full_difference=full, full_direction=_sign(full), full_evaluation_weight=denominator,
                by_block_length=by_length)
    return _jsonable(dict(
        schema='institutional-lab/blend-block-influence-development/v1',
        matched_report_hash=_hash(report), endpoint_count=n, endpoints=pairs,
        block_lengths=lengths, baselines=BASELINES, weightings=ALL_WEIGHTINGS,
        comparisons=comparisons,
        evaluation_role='frozen_prediction_contiguous_evaluation_block_omission_sensitivity',
        held_out_validation_established=False, whole_society_validated=False,
        limitations=[
            'Every contiguous block of each stated length is omitted only from scoring. Retained endpoints are the full endpoint list minus that block. Predictions and training histories remain frozen; later forecasts may have trained on omitted months.',
            'The default lengths 1, 3, 6 and 12 months were chosen after inspecting this development sample. All blocks, baselines and weightings are reported, not selected for a favorable ordering.',
            'The first three summaries weight endpoints equally; pooled realized-core scoring weights them by target flow mass. Omission removes both the corresponding numerator and denominator. These are descriptive evaluation weights, not precision weights.',
            'Adjacent blocks overlap and endpoints and reused training histories are dependent. Counts, ranges and sign reversals are sensitivity descriptions, not independent trials, a block bootstrap, cross-validation, confidence intervals or significance tests.',
            'Revised, rounded, seasonally adjusted aggregate survey flows exclude outside-universe movements. This establishes no new holdout, individual calibration, demographic fairness, causal institutional effect, whole-society validity or Lean proof. Local hashes do not authenticate sources externally.'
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
