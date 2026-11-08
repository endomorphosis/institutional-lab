"""Fixed December-2023-origin development forecast of already-inspected 2024."""
import argparse
import hashlib
import json
from pathlib import Path

from institutional_lab.empirical_labor import STATES, IDENTITY, core_matrix, source_accounting, fit_transitions, forecast_closed
from institutional_lab.empirical_labor_adaptive import fit_adaptive
from .evaluate import ROOT, TRAIN, TEST, MONTHS, load_rows, errors, aggregate
from .fetch_sources import verify_sources

METHODS = ('adaptive', 'fixed', 'lagged', 'persistence')


def evaluate(rows):
    if (not isinstance(rows, (list, tuple)) or any(not isinstance(r, dict) for r in rows)
            or tuple(r.get('month') for r in rows) != MONTHS):
        raise ValueError('fixed complete chronological source period required')
    for row in rows:
        core_matrix(row)
        source_accounting(row, row)
    training = rows[1:25]
    adaptive = fit_adaptive(training, forecast_month='2024-01', half_life_months=12.)
    fixed = fit_transitions(training)
    lagged = fit_transitions([rows[24]])
    matrices = dict(adaptive=adaptive['matrix'], fixed=fixed['matrix'],
                    lagged=lagged['matrix'], persistence=IDENTITY)
    initial = tuple(rows[24][s] for s in STATES)
    # All predictions are computed before reading evaluation-period outcomes.
    forecasts = {name: forecast_closed(initial, matrix, 12) for name, matrix in matrices.items()}
    months = []
    for horizon, row in enumerate(rows[25:], 1):
        observed = tuple(row[s] for s in STATES)
        scored = dict(month=row['month'], horizon_months=horizon, observed_stocks_thousands=observed)
        for name in METHODS:
            scored[name] = errors(forecasts[name]['months'][horizon-1]['stocks'], observed)
        months.append(scored)
    metrics = {name: aggregate(months, name, STATES) for name in METHODS}
    comparisons = {name: dict(adaptive_mae=metrics['adaptive']['mae'],
                             reference_mae=metrics[name]['mae'],
                             adaptive_better=metrics['adaptive']['mae'] < metrics[name]['mae'])
                   for name in METHODS[1:]}
    return dict(schema='institutional-lab/empirical-labor-fixed-origin/v1', states=STATES,
                units='stocks and flows in thousands of people; transition matrices are probabilities',
                origin_month='2023-12', training_months=TRAIN, evaluation_months=TEST,
                fits=dict(adaptive=adaptive, fixed=fixed, lagged=lagged),
                half_life_selection='12 months fixed without optimization in this runner',
                information_set='all four matrices frozen at December 2023; no future stock resets or flow refitting',
                forecasts=forecasts, months=months, metrics=metrics, comparisons=comparisons,
                evaluation_role='previously_inspected_development_not_holdout',
                held_out_validation_established=False, whole_society_validated=False,
                limitations=[
                    '2024 was previously inspected; this is retrospective development evaluation, not a new holdout.',
                    'Revised BLS vintage and seasonal factors can use later information; this is not historical real-time forecasting.',
                    'All paths are closed and omit external survey-scope/control changes; stock errors include this omission.',
                    'The recency-weighted matrix is fitted once and frozen, unlike the separate walk-forward adaptive path.',
                    'Conditional core transitions do not identify demographic or institutional causal mechanisms.',
                    'Survey masses are not independent person-trials; no confidence interval or scientific validity is inferred.',
                    'One short period does not establish regime robustness, duration or household mechanisms, or whole-society validity.',
                ])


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
    print(json.dumps(result['comparisons'], indent=2))


if __name__ == '__main__':
    main()
