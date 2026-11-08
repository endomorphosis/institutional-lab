"""Equal-replicate descriptive comparisons, conditional on declared run design."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import statistics

from .evaluate import CATS, evaluate
from .ingest import AGES, ROOT, serialize

DESIGN = 'independent_identically_configured_declared'
DIGESTS = ('model_artifact_sha256', 'configuration_sha256', 'observation_design_sha256')


def _summary(values):
    sd = statistics.stdev(values)
    return dict(mean=statistics.mean(values), sample_sd=sd,
                minimum=min(values), maximum=max(values),
                conditional_monte_carlo_se=sd / math.sqrt(len(values)))


def evaluate_ensemble(payload, root=ROOT):
    """Summarize runs equally, never treating person-observations as replicates.

    Manifest hashes and independence are declarations, not verified provenance.
    The existing evaluator enforces each run's observation compatibility gate.
    """
    if not isinstance(payload, dict) or set(payload) != {'manifest', 'replicates'}:
        raise ValueError('Require manifest and replicates only')
    manifest = payload['manifest']
    if (not isinstance(manifest, dict)
            or set(manifest) != set(DIGESTS) | {'replicate_design'}):
        raise ValueError('Require the three shared SHA256 digests and replicate_design')
    for name in DIGESTS:
        value = manifest[name]
        if not isinstance(value, str) or re.fullmatch(r'[0-9a-f]{64}', value) is None:
            raise ValueError(f'{name} must be a lowercase SHA256 digest')
    if manifest['replicate_design'] != DESIGN:
        raise ValueError('Require independent identically configured replicate declaration')
    runs = payload['replicates']
    if not isinstance(runs, list) or len(runs) < 2:
        raise ValueError('Require at least two replicate runs')
    seeds = set()
    results = []
    for run in runs:
        if not isinstance(run, dict) or set(run) != {'seed', 'observation'}:
            raise ValueError('Each replicate requires seed and observation only')
        seed = run['seed']
        if type(seed) is not int or seed < 0 or seed in seeds:
            raise ValueError('Replicate seeds must be unique nonnegative integers')
        seeds.add(seed)
        results.append(evaluate(run['observation'], root))
    first = results[0]
    if any(r['benchmark_use'] != first['benchmark_use'] for r in results):
        raise ValueError('All runs must share benchmark_use; do not mix tuning roles')
    if any(r['source_sha256'] != first['source_sha256'] for r in results):
        raise ValueError('Reference evidence changed between replicate evaluations')
    metrics = ('pooled_total_variation', 'acs_age_weighted_total_variation')
    return dict(
        interpretation='Equal-replicate descriptive discrepancy; no calibration or scientific validation',
        manifest=dict(manifest), manifest_status='caller_declared_not_independently_verified',
        independence_status='caller_declared_not_established_by_unique_seeds',
        observation_contract_status=first['observation_contract_status'],
        replicate_count=len(results), benchmark_use=first['benchmark_use'],
        input_sha256=hashlib.sha256(serialize(payload)).hexdigest(),
        source_sha256=dict(first['source_sha256']),
        held_out_validation_established=False, scientific_validity_established=False,
        runs=[dict(seed=run['seed'], input_sha256=r['input_sha256'],
                   person_observation_count=r['simulated_population'],
                   **{key: r[key] for key in metrics})
              for run, r in zip(runs, results)],
        metrics={key: _summary([r[key] for r in results]) for key in metrics},
        pooled_simulated_shares={c: _summary([r['pooled_simulated_shares'][c] for r in results])
                                 for c in CATS},
        by_age=[dict(age=age,
                     total_variation=_summary([r['by_age'][i]['total_variation'] for r in results]),
                     simulated_shares={c: _summary([r['by_age'][i]['simulated_shares'][c]
                                                    for r in results]) for c in CATS})
                for i, age in enumerate(AGES)],
        uncertainty='Monte Carlo SE is sample SD/sqrt(number of runs), conditional on independent identically configured replicates; excludes ACS survey and structural uncertainty',
        limitations=[
            'Distinct seeds and shared declared digests do not verify independent streams, identical configuration or provenance.',
            'Within-run recurring persons and monthly waves are not independent replicates; each run receives equal weight.',
            'Mean run discrepancy is not discrepancy of pooled counts or of the mean distribution.',
            'No confidence intervals, p-values, pass threshold, calibrated parameters or causal conclusions are supplied.',
            'Zero between-run variation does not establish precision, accuracy, predictive validity or a holdout.',
            'Benchmark-guided model selection remains tuning; repeated runs do not create independent empirical evidence.',
        ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('simulated', type=Path, help='Manifest and aggregate replicate observations JSON')
    parser.add_argument('--baseline', type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        result = evaluate_ensemble(json.loads(args.simulated.read_text()), args.baseline)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f'Mobility ensemble rejected: {exc}\n')
    print(serialize(result).decode(), end='')


if __name__ == '__main__':
    main()
