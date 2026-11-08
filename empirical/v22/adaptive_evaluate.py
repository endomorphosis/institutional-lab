"""Walk-forward development comparison on previously inspected 2024 CPS data."""
import argparse
import hashlib
import json
from pathlib import Path

from institutional_lab.empirical_labor import CORE, STATES, IDENTITY, core_matrix, fit_transitions, source_accounting, step
from institutional_lab.empirical_labor_adaptive import fit_adaptive
from .evaluate import ROOT, TRAIN, TEST, MONTHS, LIMITATIONS, load_rows, errors, flat, aggregate
from .fetch_sources import verify_sources

METHODS = ('adaptive', 'fixed', 'lagged', 'persistence')
SCORES = ('conditional_core_flow', 'transition_probability', 'closed_one_step', 'recursive_closed')


def evaluate(rows, *, half_life_months=12.):
    if (not isinstance(rows, (list, tuple)) or any(not isinstance(r, dict) for r in rows)
            or tuple(r.get('month') for r in rows) != MONTHS):
        raise ValueError('fixed complete chronological source period required')
    for row in rows:
        core_matrix(row)
        source_accounting(row, row)
    fixed = fit_transitions(rows[1:25])
    initial = tuple(rows[24][s] for s in STATES)
    recursive = {name: initial for name in METHODS}
    months = []
    for index in range(25, len(rows)):
        current, prior = rows[index], rows[index-1]
        fit = fit_adaptive(rows[1:index], forecast_month=current['month'], half_life_months=half_life_months)
        matrices = dict(adaptive=fit['matrix'], fixed=fixed['matrix'],
                        lagged=fit_transitions([prior])['matrix'], persistence=IDENTITY)
        actual = core_matrix(current)
        exposure = tuple(sum(row) for row in actual)
        actual_matrix = fit_transitions([current])['matrix']
        observed = tuple(current[s] for s in STATES)
        previous = tuple(prior[s] for s in STATES)
        result = dict(month=current['month'], adaptive_fit=fit,
                      observed_core_exposure_thousands=exposure,
                      observed_stocks_thousands=observed,
                      source_accounting=source_accounting(prior, current), matrices=matrices,
                      recursive_accounting_residuals={})
        for name, matrix in matrices.items():
            flow = step(exposure, matrix)
            one = step(previous, matrix)
            recursion = step(recursive[name], matrix)
            recursive[name] = recursion['final']
            result['recursive_accounting_residuals'][name] = recursion['accounting_residual']
            result[f'conditional_core_flow_{name}'] = errors(flat(flow['core_flows']), flat(actual))
            result[f'transition_probability_{name}'] = errors(flat(matrix), flat(actual_matrix))
            result[f'closed_one_step_{name}'] = errors(one['final'], observed)
            result[f'recursive_closed_{name}'] = errors(recursive[name], observed)
        months.append(result)
    metrics = {f'{score}_{name}': aggregate(months, f'{score}_{name}', CORE if score in SCORES[:2] else STATES)
               for score in SCORES for name in METHODS}
    comparisons = {score: {name: dict(adaptive_mae=metrics[f'{score}_adaptive']['mae'],
                                    reference_mae=metrics[f'{score}_{name}']['mae'],
                                    adaptive_better=metrics[f'{score}_adaptive']['mae'] < metrics[f'{score}_{name}']['mae'])
                            for name in METHODS[1:]} for score in SCORES}
    return dict(schema='institutional-lab/empirical-labor-adaptive/v1', states=STATES,
                units='thousands of people except transition probabilities',
                evaluation_role='previously_inspected_development_not_holdout',
                half_life_months=months[0]['adaptive_fit']['half_life_months'],
                half_life_selection=('default 12 months chosen without optimization' if months[0]['adaptive_fit']['half_life_months'] == 12.
                                     else 'caller-selected sensitivity value; not optimized by this runner or a holdout'),
                training_start='2022-01', evaluation_months=TEST, fixed_fit=fixed,
                metrics=metrics, comparisons=comparisons, months=months,
                limitations=[message for message in LIMITATIONS if not message.startswith('A constant first-order')] + [
                    '2024 was inspected before this adaptive model was proposed; this is development evaluation, not a holdout.',
                    'Recursive stocks use walk-forward matrices updated with observed prior flows; this is not a fixed-origin 12-month forecast.',
                    'Recency weights act on already seasonally adjusted flow masses; no additional seasonal adjustment is applied.',
                    'A common half life cannot model duration dependence, subgroup heterogeneity or causal institutional effects.',
                ], whole_society_validated=False, held_out_validation_established=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--half-life-months', type=float, default=12.)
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
        result = evaluate(load_rows(path), half_life_months=args.half_life_months)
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
