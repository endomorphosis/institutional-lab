"""Offline descriptive endpoint comparison; never a simulator calibration.

Accepts aggregate person counts only. The caller must implement and audit the
observation contract separately; declaring it does not prove comparability.
"""
import argparse
import hashlib
import json
from pathlib import Path

from .ingest import AGES, CATEGORIES, ROOT, extract, load_verified, profile, serialize

CONTRACT = {
    'unit': 'current_resident_person',
    'age_basis': 'completed_years_at_observation',
    'minimum_age_years': 1,
    'lookback_years': 1,
    'residence_basis': 'endpoint_house_county_state',
    'return_moves': 'same_house_if_same_endpoint',
    'coverage': 'household_and_group_quarters',
    'abroad_definition': 'foreign_country_puerto_rico_us_island_areas',
    'departures_and_deaths': 'excluded_from_current_residents',
    'survey_timing': 'observations_distributed_across_year',
}
CATS = CATEGORIES[1:]


def evaluate(payload, root=ROOT):
    """Compare a declared, independently generated observation against ACS.

    This function neither runs nor tunes a simulator. It cannot certify the
    caller's observation implementation or absence of prior benchmark exposure.
    No identifiers, free-form metadata, microdata or parameter values are emitted.
    """
    if not isinstance(payload, dict) or set(payload) != {
            'observation_contract', 'benchmark_use', 'counts'}:
        raise ValueError('Require observation_contract, benchmark_use and counts only')
    contract = payload['observation_contract']
    if (not isinstance(contract, dict) or set(contract) != set(CONTRACT)
            or any(type(contract[k]) is not type(v) or contract[k] != v
                   for k, v in CONTRACT.items())):
        raise ValueError('Observation contract mismatch; raw migration events are not ACS observations')
    use = payload['benchmark_use']
    if use not in ('not_used_for_tuning_declared', 'used_for_tuning', 'unknown'):
        raise ValueError('Declare benchmark_use explicitly')
    counts = payload['counts']
    if not isinstance(counts, dict) or set(counts) != set(AGES):
        raise ValueError('Require all 15 ACS age bins, without a pooled total')
    for age in AGES:
        row = counts[age]
        if not isinstance(row, dict) or set(row) != set(CATS):
            raise ValueError('Require exactly five residence categories for every age bin')
        if any(type(n) is not int or n < 0 for n in row.values()):
            raise ValueError('Counts must be nonnegative integers, not weights or probabilities')
        if not sum(row.values()):
            raise ValueError('Every age bin needs a positive population for standardization')
    # Read authoritative, hash-verified raw evidence, not a mutable derived profile.
    blobs = load_verified(Path(root))
    reference = profile(extract(blobs['acsdt1y2024-b07001.dat'], blobs['B07001.json']))
    total = sum(sum(row.values()) for row in counts.values())
    pooled = {c: sum(row[c] for row in counts.values()) / total for c in CATS}
    observed = reference['summaries'][0]
    age_results = []
    for row in reference['summaries'][1:]:
        age = row['age']
        n = sum(counts[age].values())
        shares = {c: counts[age][c] / n for c in CATS}
        gaps = {c: shares[c] - row['shares'][c] for c in CATS}
        age_results.append(dict(age=age, simulated_population=n,
            simulated_shares=shares, acs_shares=row['shares'],
            share_difference=gaps, total_variation=0.5*sum(abs(v) for v in gaps.values()),
            acs_age_weight=row['population']/observed['population']))
    return dict(
        interpretation='Descriptive discrepancy only; no causal, predictive or ESS validation',
        observation_contract_status='caller_declared_not_independently_verified',
        benchmark_use=use, held_out_validation_established=False,
        scientific_validity_established=False,
        input_sha256=hashlib.sha256(serialize(payload)).hexdigest(),
        source_sha256={name: hashlib.sha256(blob).hexdigest() for name, blob in blobs.items()},
        simulated_population=total, acs_population=observed['population'],
        pooled_simulated_shares=pooled, pooled_acs_shares=observed['shares'],
        pooled_total_variation=0.5*sum(abs(pooled[c]-observed['shares'][c]) for c in CATS),
        acs_age_weighted_total_variation=sum(r['acs_age_weight']*r['total_variation'] for r in age_results),
        by_age=age_results,
        uncertainty='No p-values, confidence intervals, pass threshold or derived share MOEs; ACS survey uncertainty and simulation variability are not modeled',
        limitations=[
            'Matching composition does not identify migration motives, hazards, costs or institutional effects.',
            'No policy parameters are fitted or changed; repeated benchmark-guided selection is tuning.',
            'Age standardization removes marginal age mix differences, not selection or other confounding.',
            'The synthetic model must supply house geography, calendar time and current-resident observation independently.',
            'Zero discrepancy can arise by copying the benchmark and is not validation.',
        ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('simulated', type=Path, help='Aggregate observation JSON; never person records')
    parser.add_argument('--baseline', type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        result = evaluate(json.loads(args.simulated.read_text()), args.baseline)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f'Mobility comparison rejected: {exc}\n')
    print(serialize(result).decode(), end='')


if __name__ == '__main__':
    main()
