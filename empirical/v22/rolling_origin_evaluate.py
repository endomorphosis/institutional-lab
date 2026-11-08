"""Exploratory rolling-origin endpoint scores on previously inspected CPS data."""
import argparse
import hashlib
import json
from pathlib import Path

from institutional_lab.empirical_labor import STATES, IDENTITY, core_matrix, source_accounting, fit_transitions, forecast_closed
from institutional_lab.empirical_labor_adaptive import fit_adaptive
from .evaluate import ROOT, MONTHS, load_rows, errors, aggregate
from .fetch_sources import verify_sources

HORIZONS = (1, 3, 6, 12)
METHODS = ('adaptive', 'expanding_pooled', 'lagged', 'persistence')


def _summary(records):
    metrics = {name: aggregate(records, name, STATES) for name in METHODS}
    return dict(origin_count=len(records), origins=[r['origin_month'] for r in records],
                metrics=metrics,
                comparisons={name: dict(adaptive_mae=metrics['adaptive']['mae'],
                    reference_mae=metrics[name]['mae'],
                    adaptive_better=metrics['adaptive']['mae'] < metrics[name]['mae'])
                    for name in METHODS[1:]})


def evaluate(rows):
    if (not isinstance(rows, (list, tuple)) or any(not isinstance(r, dict) for r in rows)
            or tuple(r.get('month') for r in rows) != MONTHS):
        raise ValueError('complete chronological Dec2021-Dec2024 source period required')
    for row in rows:
        core_matrix(row)
        source_accounting(row, row)
    by_horizon = {h: [] for h in HORIZONS}
    origins = []
    # Index 12 is Dec2022, the first origin with 12 full training months.
    for index in range(12, len(rows)-1):
        training = rows[1:index+1]
        adaptive = fit_adaptive(training, forecast_month=rows[index+1]['month'], half_life_months=12.)
        fixed = fit_transitions(training)
        lagged = fit_transitions([rows[index]])
        matrices = dict(adaptive=adaptive['matrix'], expanding_pooled=fixed['matrix'],
                        lagged=lagged['matrix'], persistence=IDENTITY)
        eligible = [h for h in HORIZONS if index+h < len(rows)]
        initial = tuple(rows[index][s] for s in STATES)
        forecasts = {name: forecast_closed(initial, matrix, max(eligible)) for name, matrix in matrices.items()}
        origins.append(dict(origin_month=rows[index]['month'], training_months=tuple(r['month'] for r in training),
                            initial_stocks_thousands=initial, fits=dict(adaptive=adaptive, expanding_pooled=fixed, lagged=lagged),
                            matrices=matrices, eligible_horizons=eligible))
        for horizon in eligible:
            target = rows[index+horizon]
            observed = tuple(target[s] for s in STATES)
            predictions = {name: forecasts[name]['months'][horizon-1]['stocks'] for name in METHODS}
            record = dict(origin_month=rows[index]['month'], target_month=target['month'],
                          horizon_months=horizon, observed_stocks_thousands=observed,
                          predicted_stocks_thousands=predictions)
            record.update({name: errors(predictions[name], observed) for name in METHODS})
            by_horizon[horizon].append(record)
    common = {r['origin_month'] for r in by_horizon[12]}
    return dict(schema='institutional-lab/empirical-labor-rolling-origin/v1', states=STATES,
                units='stock errors in thousands of people; equal weight per origin and state within each horizon',
                evaluation_role='exploratory_previously_inspected_development_not_holdout',
                half_life_months=12., half_life_selection='fixed without optimization in this runner',
                information_set='training starts Jan2022, minimum12 months; all matrices and initial stocks frozen separately at each origin',
                origins=origins,
                by_horizon={str(h): dict(**_summary(by_horizon[h]), endpoints=by_horizon[h]) for h in HORIZONS},
                common_origin_subset={str(h): _summary([r for r in by_horizon[h] if r['origin_month'] in common]) for h in HORIZONS},
                held_out_validation_established=False, whole_society_validated=False,
                limitations=[
                    'All periods have been inspected; rolling origins are exploratory development evaluation, not a new holdout.',
                    'Overlapping forecast windows and reused observations are dependent; no IID confidence intervals or p-values.',
                    'Current revised BLS vintage and seasonal adjustment may use later information; not historical real-time forecasts.',
                    'Different horizons have different eligible origin sets; the common-origin subset exposes this composition difference.',
                    'No heterogeneous-horizon pooled headline score is supplied.',
                    'Closed paths omit external scope changes; errors include that omission.',
                    'No causal, prospective, regime-robustness or whole-society validation is established.',
                ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    empirical = ROOT.parent.resolve()
    if output == empirical or empirical in output.parents:
        parser.error('output must be outside empirical input tree')
    if output.exists(): parser.error('refusing to overwrite an existing report')
    try:
        manifest = verify_sources()
        path = ROOT / 'sources/monthly.csv'
        result = evaluate(load_rows(path))
    except (ValueError, OSError) as error:
        parser.error(str(error))
    result['source_manifest'] = manifest
    result['source_csv_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open('x') as stream:
        stream.write(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps({h: row['comparisons'] for h, row in result['by_horizon'].items()}, indent=2))


if __name__ == '__main__':
    main()
