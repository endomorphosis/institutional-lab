"""Exploratory compatibility of stipulated spell-age schedules with pooled CPS rows.

This is a reconstruction diagnostic, not a duration estimator or forecast test.
"""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from institutional_lab.cohort_share_forecast import _distribution
from institutional_lab.empirical_exit_game import _hash, _jsonable
from institutional_lab.prevalent_duration_labor import prevalent_duration_labor
from institutional_lab.shared_exit_game import _exact
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from .calibration_sensitivity import fit_window
from .duration_labor import tilt_later_hazards


STATES = 'EUN'


def _matrix(value):
    if type(value) not in (list, tuple) or len(value) != 3:
        raise ValueError('three transition rows required')
    return tuple(_distribution(row) for row in value)


def mixture_compatibility(source_matrix, age_matrices, state_age_weights,
                          origin_exposures=None):
    """Compare age-mixed rows with a target using bounded exact inputs.

    Weights are conditional on origin state. Matrices and weight entries are
    indexed by spell age minus one. Zero weights are allowed but all supplied
    rows must be valid. This does not estimate weights or propagate ages.
    """
    return _mixture_compatibility(source_matrix, age_matrices, state_age_weights,
                                  origin_exposures, 128)


def _mixture_compatibility(source_matrix, age_matrices, state_age_weights,
                           origin_exposures, bit_limit):
    source = _matrix(source_matrix)
    if type(age_matrices) not in (list, tuple) or not 1 <= len(age_matrices) <= 12:
        raise ValueError('one to twelve age-specific matrices required')
    matrices = tuple(_matrix(matrix) for matrix in age_matrices)
    if type(state_age_weights) not in (list, tuple) or len(state_age_weights) != 3:
        raise ValueError('one conditional age distribution per E/U/N origin required')
    weights = []
    for row in state_age_weights:
        if type(row) not in (list, tuple) or len(row) != len(matrices):
            raise ValueError('one age weight per supplied matrix required')
        row = tuple(_exact(value, 'age weight', bit_limit) for value in row)
        if min(row) < 0 or sum(row) != 1:
            raise ValueError('nonnegative normalized conditional age weights required')
        weights.append(row)
    exposure_weights = None
    if origin_exposures is not None:
        if type(origin_exposures) not in (list, tuple) or len(origin_exposures) != 3:
            raise ValueError('three nonnegative origin exposures required')
        exposures = tuple(_exact(x, 'origin exposure', bit_limit) for x in origin_exposures)
        if min(exposures) < 0 or sum(exposures) <= 0:
            raise ValueError('nonnegative origin exposures with positive total required')
        exposure_weights = tuple(x / sum(exposures) for x in exposures)

    implied = tuple(tuple(sum((weights[i][a] * matrix[i][j]
                              for a, matrix in enumerate(matrices)), F(0))
                          for j in range(3)) for i in range(3))
    by_state = {}
    for i, state in enumerate(STATES):
        residual = tuple(p - q for p, q in zip(implied[i], source[i]))
        if sum(implied[i]) != 1 or min(implied[i]) < 0 or sum(residual) != 0:
            raise ValueError('mixture conservation failed')
        l1 = sum(map(abs, residual))
        by_state[state] = dict(source_row=source[i], implied_row=implied[i],
                               signed_residual=residual, l1=l1,
                               total_variation=l1 / 2,
                               mean_absolute_cell_residual=l1 / 3)
    metrics = ('total_variation', 'mean_absolute_cell_residual')
    result = dict(state_age_weights=tuple(weights), age_matrices=matrices,
                  implied_matrix=implied, by_state=by_state,
                  equal_row_mean={key: sum(by_state[s][key] for s in STATES) / 3
                                  for key in metrics},
                  maximum_absolute_cell_residual=max(abs(v) for row in by_state.values()
                                                     for v in row['signed_residual']),
                  exactly_matches_target=implied == source)
    if exposure_weights is not None:
        result['origin_exposure_weights'] = exposure_weights
        result['origin_exposure_weighted_mean'] = {
            key: sum(exposure_weights[i] * by_state[s][key]
                     for i, s in enumerate(STATES)) for key in metrics}
    return result


def propagate_compatible_mix(source_matrix, age_matrices, state_age_weights, initial_shares):
    """Advance an initial state-age distribution once and examine the next row.

    This is a closed, stipulated three-state model, not an estimator. A stay
    ages a spell by one; a switch starts a new spell at age one. The returned
    conditional rows describe the model at the next origin, not observed flows.
    Exactly three matrices are required, with zero initial weight on age three.
    Every next-origin state must have positive mass; otherwise the conditional
    row is undefined and this deliberately narrow diagnostic raises ValueError.
    Supplied inputs retain the 128-bit limit; internally derived weights use
    a larger 12000-bit arithmetic budget.
    """
    shares = _distribution(initial_shares)
    if len(shares) != 3:
        raise ValueError('three initial state shares required')
    initial = mixture_compatibility(source_matrix, age_matrices, state_age_weights)
    matrices = initial['age_matrices']
    weights = initial['state_age_weights']
    if len(matrices) != 3 or any(row[2] for row in weights):
        raise ValueError('three ages with no initial age-three mass required')
    next_joint = [[F(0) for _ in range(3)] for _ in STATES]
    for origin in range(3):
        for age in range(2):
            mass = shares[origin] * weights[origin][age]
            for destination in range(3):
                next_age = age + 1 if destination == origin else 0
                next_joint[destination][next_age] += mass * matrices[age][origin][destination]
    next_shares = tuple(sum(row) for row in next_joint)
    if sum(next_shares) != 1 or min(next_shares) <= 0:
        raise ValueError('all next-origin states must have positive mass')
    next_weights = tuple(tuple(mass / total for mass in row)
                         for row, total in zip(next_joint, next_shares))
    next_compatibility = _mixture_compatibility(source_matrix, matrices, next_weights, next_shares, 12000)
    next_compatibility['modeled_next_state_weights'] = next_compatibility.pop('origin_exposure_weights')
    next_compatibility['modeled_next_state_weighted_mean'] = next_compatibility.pop('origin_exposure_weighted_mean')
    next_matrix = next_compatibility['implied_matrix']
    second_shares = tuple(sum(next_shares[i] * next_matrix[i][j] for i in range(3))
                          for j in range(3))
    target = _matrix(source_matrix)
    baseline_first = tuple(sum(shares[i] * target[i][j] for i in range(3)) for j in range(3))
    baseline_second = tuple(sum(baseline_first[i] * target[i][j] for i in range(3)) for j in range(3))
    if sum(second_shares) != 1 or (initial['exactly_matches_target'] and next_shares != baseline_first):
        raise ValueError('dynamic mixture conservation failed')
    return dict(initial_state_shares=shares, initial_compatibility=initial,
                next_state_age_joint=tuple(tuple(row) for row in next_joint),
                next_state_shares=next_shares, next_compatibility=next_compatibility,
                second_step_state_shares=second_shares,
                repeated_target_second_step_shares=baseline_second,
                second_step_share_residual=tuple(a-b for a,b in zip(second_shares, baseline_second)))


def observational_equivalence_witness(matrix, initial_shares=None):
    """Construct two schedules with the same age-mixed row but different survival.

    Perturb only U->E and U->U at ages one and two, in opposite directions;
    retain the source at age three. The chosen epsilon keeps both rows valid.
    """
    matrix = _matrix(matrix)
    q, p = matrix[1][:2]
    epsilon = min(p, q) / 2
    if epsilon <= 0:
        raise ValueError('positive U->E and U->U cells required for witness')
    age_one = [list(row) for row in matrix]
    age_two = [list(row) for row in matrix]
    age_one[1][0] -= epsilon
    age_one[1][1] += epsilon
    age_two[1][0] += epsilon
    age_two[1][1] -= epsilon
    age_one, age_two = _matrix(age_one), _matrix(age_two)
    # Age three is needed by the second transition, not by the initial mixture.
    weights = (F(1, 2), F(1, 2), F(0))
    cases = {}
    for label, schedule in (('A', (age_one, age_two, matrix)),
                            ('B', (age_two, age_one, matrix))):
        compatibility = mixture_compatibility(matrix, schedule, (weights,) * 3)
        duration = prevalent_duration_labor('U', weights, schedule, 2)
        dynamic = (propagate_compatible_mix(matrix, schedule, (weights,) * 3, initial_shares)
                   if initial_shares is not None else None)
        cases[label] = dict(compatibility=compatibility, dynamic_mixture=dynamic,
                           one_step_no_first_exit=F(duration['history'][0]['uninterrupted_initial_state']),
                           two_step_no_first_exit=F(duration['history'][1]['uninterrupted_initial_state']))
    survival_a = ((p + epsilon) * (p - epsilon) + (p - epsilon) * p) / 2
    survival_b = ((p - epsilon) * (p + epsilon) + (p + epsilon) * p) / 2
    if (not all(c['compatibility']['exactly_matches_target'] for c in cases.values())
            or cases['A']['one_step_no_first_exit'] != p
            or cases['B']['one_step_no_first_exit'] != p
            or cases['A']['two_step_no_first_exit'] != survival_a
            or cases['B']['two_step_no_first_exit'] != survival_b
            or survival_b - survival_a != p * epsilon):
        raise ValueError('observational-equivalence witness reconciliation failed')
    return dict(initial_state='U', initial_age_weights=weights, epsilon=epsilon,
                source_stay_probability=p, cases=cases,
                two_step_survival_B_minus_A=survival_b - survival_a,
                interpretation='Constructed non-identification example for one pooled one-step table under a fixed stipulated age mix; not two empirically estimated schedules.')


def evaluate(path):
    matrix, fit = fit_window(path, 24)
    exposures = tuple(map(F, fit['origin_exposure_thousands']))
    weights = ((F(1, 2), F(1, 2)),) * 3
    cases = {}
    for label, multiplier in (('half_exit_odds', F(1, 2)),
                              ('unchanged_exit_odds', F(1)),
                              ('double_exit_odds', F(2))):
        later = tilt_later_hazards(matrix, multiplier)
        cases[label] = dict(age_two_exit_odds_multiplier=multiplier,
                            compatibility=mixture_compatibility(matrix, (matrix, later),
                                                                weights, exposures))
    return _jsonable(dict(
        schema='institutional-lab/duration-calibration-compatibility/v1',
        evaluation_role='exploratory_inspected_development_pooled_reconstruction',
        states=STATES, source_fit=fit, source_fit_sha256=_hash(fit),
        cases=cases, observational_equivalence=observational_equivalence_witness(
            matrix, tuple(x / sum(exposures) for x in exposures)),
        units=dict(probabilities='dimensionless',
                   residuals_and_scores='dimensionless probability differences; 1 = 100 percentage points',
                   origin_exposures='summed monthly represented-core origin flow masses in thousands; repeated observations, not unique people'),
        held_out_validation_established=False, duration_calibration_established=False,
        whole_society_validated=False,
        limitations=[
            'Target rows normalize Jan2022-Dec2023 destination-labeled rounded BLS CPS core flows by pooled origin exposure (Dec2021->Jan2022 through Nov2023->Dec2023). They are exposure-weighted pooled rows, not a single-month table or measured age-one transition probabilities.',
            'The age-one matrix is set equal to the pooled target only as an explicit unvalidated assumption. Age-two exit odds multipliers 1/2, 1 and 2 and half-at-each-age weights are stipulated, not fitted or estimated.',
            'Age weights are conditional on each initial E/U/N state. In the static comparisons, pooled observed core-flow exposures weight discrepancies across origin states; they contain no measured spell-age information and are not origin stock shares.',
            'Equal-row mean absolute cell residual averages absolute probability discrepancies across all nine cells. Row total variation is half the L1 row residual; static weighted scores reuse the same source exposures for every schedule; dynamic scores use modeled next-state shares.',
            'Exact agreement is only with this pooled rounded-flow target at the stipulated initial age mix. It establishes neither agreement in any individual month nor future aggregate agreement as ages evolve.',
            'The witness uses the same fixed initial age mix in both schedules. Two-step no-first-exit survival excludes returns; it is a stipulated model probability, not an observed duration distribution.',
            'The dynamic witness stipulates initial state shares proportional to pooled core origin exposures as a convenient proxy, not measured stock shares. After one modeled transition, stayers age and switchers reset to age one; all modeled states have positive mass. The next-origin rows and two-step state shares are model outputs, not observed future transitions or empirical validation.',
            'No forecasts, new observations, duration estimates, causal effects, significance tests, IID intervals or external validation are supplied. Revised survey estimates and already-inspected sources do not establish a holdout.',
            'Rational arithmetic is exact for retained rounded source numbers and chosen model inputs, not exact population probabilities. Executable identities and regression tests are not Lean proofs or empirical validation.',
            'Core rows condition on remaining in the represented civilian noninstitutional age-16+ survey universe. Scope flows, unobserved heterogeneity and job-to-job moves are not modeled; state spells are not job spells. Historical sources, defaults and adverse benchmarks are unchanged.'
        ]))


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
