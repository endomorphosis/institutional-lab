"""Stationary aggregate compatibility does not identify spell-duration timing."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from institutional_lab.cohort_share_forecast import _distribution
from institutional_lab.empirical_exit_game import _hash, _jsonable
from institutional_lab.stationary_duration_labor import stationary_duration_labor
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from .calibration_sensitivity import fit_window


def stationary_equivalence_witness(matrix):
    """Construct same-row equilibria with different new/prevalent survival.

    For exit probability e, compare constant hazard e with age-one hazard
    (1+e)/2 and later hazard e/2, preserving exit destination proportions.
    Both have mean spell length 1/e and the same equilibrium aggregate row.
    """
    if type(matrix) not in (list, tuple) or len(matrix) != 3:
        raise ValueError('three exact transition rows required')
    matrix = tuple(_distribution(row) for row in matrix)
    first, tail = [], []
    for i, row in enumerate(matrix):
        exit_probability = 1 - row[i]
        if not 0 < exit_probability < 1:
            raise ValueError('strictly interior source stay probabilities required')
        for target, hazard in ((first, (1 + exit_probability) / 2),
                               (tail, exit_probability / 2)):
            target.append(tuple(1 - hazard if j == i else row[j] * hazard / exit_probability
                                for j in range(3)))
    cases = dict(constant=stationary_duration_labor((matrix, matrix)),
                 early_exit=stationary_duration_labor((first, tail)))
    target = _jsonable(matrix)
    difference = {}
    for state in 'EUN':
        a, b = (case['by_state'][state] for case in cases.values())
        difference[state] = dict(
            new_spell_one_step_survival=F(b['no_first_exit_probability']['new_spell'][1])
                - F(a['no_first_exit_probability']['new_spell'][1]),
            prevalent_two_step_survival=F(b['no_first_exit_probability']['prevalent_spell'][2])
                - F(a['no_first_exit_probability']['prevalent_spell'][2]))
        if a['mean_new_spell_periods'] != b['mean_new_spell_periods']:
            raise ValueError('witness mean duration mismatch')
    if (any(case['implied_transition_matrix'] != target for case in cases.values())
            or cases['constant']['state_shares'] != cases['early_exit']['state_shares']
            or cases['constant']['stationary_one_step_joint'] != cases['early_exit']['stationary_one_step_joint']):
        raise ValueError('stationary equivalence witness failed')
    return _jsonable(dict(cases=cases, early_exit_minus_constant=difference))


def evaluate(path):
    matrix, fit = fit_window(path, 24)
    return dict(
        schema='institutional-lab/stationary-duration-diagnostic/v1',
        evaluation_role='constructed_stationary_nonidentification_on_inspected_pooled_rows',
        source_fit=fit, source_fit_sha256=_hash(fit),
        witness=stationary_equivalence_witness(matrix),
        units=dict(probabilities='dimensionless', spell_length='model periods; one imposed source month per step'),
        held_out_validation_established=False, duration_calibration_established=False,
        stationarity_empirically_established=False, whole_society_validated=False,
        limitations=[
            'The Jan2022-Dec2023 pooled rounded CPS rows are unchanged, revised, inspected aggregate survey estimates, not measured age-specific hazards.',
            'Both schedules and constant infinite tails are constructed assumptions. Each uses its own derived equilibrium age mix; equal aggregate rows and stationary flows do not identify duration timing.',
            'The derived stationary state shares are not observed CPS stocks or pooled origin-exposure shares. Neither observed stationarity nor a fit to all individual months is established.',
            'Equal mean new-spell length does not imply equal survival. Prevalent and newly entered spells have different conditioning; first-exit survival excludes returns.',
            'These closed three-state models omit scope changes, demographic structure, heterogeneity and job-to-job transitions. Labor-state spells are not job spells.',
            'No new data, forecast, uncertainty interval, causal estimate, duration calibration, holdout or whole-society validation. Exact arithmetic and executable identities are not new Lean proofs.'
        ])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    output = args.output.resolve()
    repository = ROOT.parent.parent.resolve()
    for protected in (repository / 'empirical', repository / 'history'):
        if output == protected or protected in output.parents:
            parser.error('output must be outside empirical input and historical trees')
    if output.exists():
        parser.error('refusing to overwrite an existing report')
    try:
        proof = verify_sources()
        path = ROOT / 'sources/monthly.csv'
        result = evaluate(path)
        result['source_verification'] = dict(labor=proof, external_source_authentication=False)
        result['labor_csv_sha256'] = hashlib.sha256(path.read_bytes()).hexdigest()
        output.parent.mkdir(parents=True, exist_ok=True)
        with output.open('x') as stream:
            stream.write(json.dumps(result, indent=2, allow_nan=False) + '\n')
    except (ValueError, OSError) as error:
        parser.error(str(error))


if __name__ == '__main__':
    main()
