"""Offline, fixed-split retrospective CPS transition assessment.

Run: python -m empirical.v22.evaluate --output runs/labor-retrospective.json
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

from empirical.v22.fetch_sources import verify_sources

from institutional_lab.empirical_labor import (
    CORE, STATES, IDENTITY, core_matrix, fit_transitions, source_accounting, step,
)

ROOT = Path(__file__).resolve().parent
TRAIN = tuple(f'{y}-{m:02}' for y in (2022, 2023) for m in range(1, 13))
TEST = tuple(f'2024-{m:02}' for m in range(1, 13))
MONTHS = ('2021-12',) + TRAIN + TEST
FIELDS = ('month',) + STATES + CORE + ('OE', 'OU', 'ON', 'EO', 'UO', 'NO')
LIMITATIONS = [
    'Descriptive aggregate monthly transition model, not causal whole-society validation.',
    'Current revised BLS vintage; this retrospective split is not a real-time forecast or pristine prospective holdout.',
    '2022-2023 training and 2024 evaluation cover one short period; no recession, pandemic, or regime robustness is established.',
    'Core row probabilities condition on remaining in the represented civilian noninstitutional age-16+ survey universe.',
    'Survey estimates and seasonal adjustment are not independent individual trials; no synthetic-sample confidence intervals.',
    'Conditional flow scores use outcome-period core origin exposures; scope-conditioned scores use outcome-period external scope flows. Neither is an unconditional forecast.',
    'Other inflows/outflows include population-control adjustments; they are not identified deaths, aging, or migration hazards.',
    'Closed-system forecasts deliberately omit external scope change; errors include that omission.',
    'A constant first-order transition matrix omits duration, subgroup heterogeneity, job-to-job changes, wages, and household dependence.',
    'CPS flows are not linked to ACS household-income or demographic cohorts. No joint distribution or demographic coupling is claimed.',
]


def load_rows(path):
    with Path(path).open(newline='') as stream:
        reader = csv.DictReader(stream)
        if reader.fieldnames != list(FIELDS):
            raise ValueError('exact ordered monthly source schema required')
        rows = []
        for raw in reader:
            if None in raw or any(raw[k] is None for k in FIELDS):
                raise ValueError('malformed CSV row')
            row = {'month': raw['month']}
            try:
                row.update({k: float(raw[k]) for k in FIELDS[1:]})
            except (ValueError, TypeError) as error:
                raise ValueError('missing/non-numeric observation') from error
            core_matrix(row)
            # Validate stocks and all signed scope values, without requiring ledger
            # feasibility for the artificial validation call.
            source_accounting(row, row)
            rows.append(row)
    if tuple(r['month'] for r in rows) != MONTHS:
        raise ValueError('exact contiguous Dec2021-Dec2024 observations required')
    return rows


def errors(predicted, observed):
    signed = [p - o for p, o in zip(predicted, observed)]
    return {'signed_error': signed, 'mae': sum(map(abs, signed)) / len(signed)}


def flat(matrix):
    return [value for row in matrix for value in row]


def aggregate(months, key, labels):
    vectors = [row[key]['signed_error'] for row in months]
    per_cell = {label: sum(abs(v[i]) for v in vectors) / len(vectors)
                for i, label in enumerate(labels)}
    return {'mae': sum(per_cell.values()) / len(labels), 'mae_by_cell': per_cell,
            'mean_signed_error_by_cell': {label: sum(v[i] for v in vectors) / len(vectors)
                                         for i, label in enumerate(labels)}}


def evaluate(rows):
    for row in rows:
        core_matrix(row)
        source_accounting(row, row)
    if tuple(r['month'] for r in rows) != MONTHS:
        raise ValueError('fixed complete chronological split required')
    by_month = {r['month']: r for r in rows}
    fit = fit_transitions([by_month[m] for m in TRAIN])
    matrix = fit['matrix']
    months = []
    recursive = tuple(by_month['2023-12'][s] for s in STATES)
    initial = recursive
    for index in range(25, 37):
        current, prior = rows[index], rows[index - 1]
        actual_core = core_matrix(current)
        exposure = tuple(sum(row) for row in actual_core)
        actual_matrix = fit_transitions([current])['matrix']
        lagged_matrix = fit_transitions([prior])['matrix']
        predicted_core = step(exposure, matrix)['core_flows']
        reference_core = step(exposure, lagged_matrix)['core_flows']
        previous_stocks = tuple(prior[s] for s in STATES)
        observed = tuple(current[s] for s in STATES)
        incoming = tuple(current['O' + s] for s in STATES)
        outgoing = tuple(current[s + 'O'] for s in STATES)
        closed = step(previous_stocks, matrix)
        conditioned = step(previous_stocks, matrix, scope_in=incoming, scope_out=outgoing)
        identity_conditioned = step(previous_stocks, IDENTITY, scope_in=incoming, scope_out=outgoing)
        recursive = step(recursive, matrix)['final']
        months.append({
            'month': current['month'],
            'source_accounting': source_accounting(prior, current),
            'observed_core_exposure_thousands': exposure,
            'observed_stocks_thousands': observed,
            'conditional_core_flow_model': errors(flat(predicted_core), flat(actual_core)),
            'conditional_core_flow_lagged_matrix': errors(flat(reference_core), flat(actual_core)),
            'transition_probability_model': errors(flat(matrix), flat(actual_matrix)),
            'transition_probability_lagged_matrix': errors(flat(lagged_matrix), flat(actual_matrix)),
            'closed_one_step_model': errors(closed['final'], observed),
            'closed_one_step_persistence': errors(previous_stocks, observed),
            'scope_conditioned_model': errors(conditioned['final'], observed),
            'scope_conditioned_identity': errors(identity_conditioned['final'], observed),
            'recursive_closed_model': errors(recursive, observed),
            'recursive_closed_persistence': errors(initial, observed),
            'scope_conditioned_ledger': conditioned,
        })
    keys = ('conditional_core_flow_model', 'conditional_core_flow_lagged_matrix',
            'transition_probability_model', 'transition_probability_lagged_matrix',
            'closed_one_step_model', 'closed_one_step_persistence',
            'scope_conditioned_model', 'scope_conditioned_identity',
            'recursive_closed_model', 'recursive_closed_persistence')
    metrics = {k: aggregate(months, k, CORE if k.startswith(('conditional_', 'transition_')) else STATES)
               for k in keys}
    comparisons = {}
    for name, model, reference in (
        ('conditional_core_flows', keys[0], keys[1]),
        ('transition_probabilities', keys[2], keys[3]),
        ('closed_one_step_stocks', keys[4], keys[5]),
        ('scope_conditioned_stocks', keys[6], keys[7]),
        ('recursive_closed_stocks', keys[8], keys[9]),
    ):
        comparisons[name] = {'model_mae': metrics[model]['mae'], 'baseline_mae': metrics[reference]['mae'],
                             'model_better': metrics[model]['mae'] < metrics[reference]['mae']}
    return {'schema': 'institutional-lab/empirical-labor/v1', 'states': STATES,
            'units': 'thousands of people except transition probabilities',
            'training_months': TRAIN, 'evaluation_months': TEST, 'fit': fit,
            'additional_diagnostics': ['recursive_closed_stocks (added during implementation, not in initial protocol)'],
            'metrics': metrics, 'comparisons': comparisons, 'months': months,
            'limitations': LIMITATIONS, 'whole_society_validated': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    empirical = ROOT.parent.resolve()
    if output == empirical or empirical in output.parents:
        parser.error('output must be outside empirical input tree')
    manifest = verify_sources()
    path = ROOT / 'sources/monthly.csv'
    result = evaluate(load_rows(path))
    result['source_manifest'] = manifest
    result['source_csv_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    print(json.dumps(result['comparisons'], indent=2))


if __name__ == '__main__':
    main()
