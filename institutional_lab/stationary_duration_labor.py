"""Exact renewal equilibrium for stipulated E/U/N duration schedules.

The last supplied age row repeats forever. Its age class is an open tail,
not a maximum duration or censoring boundary. This is not an estimator.
"""
from fractions import Fraction as F

from .cohort_share_forecast import _distribution
from .empirical_exit_game import _jsonable
from .shared_exit_game import _exact


def _bounded(value):
    return _exact(value, 'renewal equilibrium result', 12000)


def stationary_duration_labor(age_matrices, horizon=12):
    """Return the invariant state/age law and two first-exit survival laws.

    Supply 1..12 exact 3x3 stochastic matrices (128-bit cells). Matrix k is
    used at age k+1, with the final matrix used at every later age. Positive
    tail exit probabilities and an irreducible embedded jump chain are
    required. Stationarity does not imply convergence from every initial law.
    """
    if type(horizon) is not int or not 0 <= horizon <= 12:
        raise ValueError('integer horizon 0..12 required')
    if type(age_matrices) not in (list, tuple) or not 1 <= len(age_matrices) <= 12:
        raise ValueError('one to twelve age-specific matrices required')
    matrices = []
    for matrix in age_matrices:
        if type(matrix) not in (list, tuple) or len(matrix) != 3:
            raise ValueError('three E/U/N transition rows required')
        matrices.append(tuple(_distribution(row) for row in matrix))
    matrices = tuple(matrices)
    ages = len(matrices)
    if any(matrices[-1][i][i] == 1 for i in range(3)):
        raise ValueError('strictly positive exit probability in every tail row required')

    # Expected visits to each age class per newly entered spell. The open
    # tail uses an infinite geometric sum, not a finite-horizon truncation.
    visits, lengths, jumps, age_weights = [], [], [], []
    for i in range(3):
        survival = F(1)
        row = []
        for matrix in matrices[:-1]:
            row.append(survival)
            survival = _bounded(survival * matrix[i][i])
        row.append(_bounded(survival / (1 - matrices[-1][i][i])))
        length = _bounded(sum(row))
        jump = tuple(_bounded(sum(row[a] * matrices[a][i][j] for a in range(ages)))
                     if j != i else F(0) for j in range(3))
        if sum(jump) != 1 or min(jump) < 0:
            raise ValueError('embedded exit distribution failed to conserve mass')
        visits.append(tuple(row))
        lengths.append(length)
        jumps.append(jump)
        age_weights.append(tuple(_bounded(x / length) for x in row))

    # Three-state directed spanning-tree weights for the embedded jump chain.
    q = jumps
    trees = (
        q[1][0]*q[2][0] + q[1][0]*q[2][1] + q[1][2]*q[2][0],
        q[0][1]*q[2][1] + q[0][1]*q[2][0] + q[0][2]*q[2][1],
        q[0][2]*q[1][2] + q[0][1]*q[1][2] + q[0][2]*q[1][0],
    )
    if min(trees) <= 0:
        raise ValueError('irreducible embedded three-state jump chain required')
    embedded = tuple(_bounded(x / sum(trees)) for x in trees)
    mean_cycle = _bounded(sum(embedded[i] * lengths[i] for i in range(3)))
    shares = tuple(_bounded(embedded[i] * lengths[i] / mean_cycle) for i in range(3))
    joint = tuple(tuple(_bounded(shares[i] * w) for w in age_weights[i]) for i in range(3))
    implied = tuple(tuple(_bounded(sum(age_weights[i][a] * matrices[a][i][j]
                                      for a in range(ages))) for j in range(3))
                    for i in range(3))
    flows = tuple(tuple(_bounded(shares[i] * implied[i][j]) for j in range(3))
                  for i in range(3))
    # Check the invariant law directly on the finite exact age-class chain.
    advanced = [[F(0)] * ages for _ in range(3)]
    for i in range(3):
        for a in range(ages):
            for j in range(3):
                next_age = min(a + 1, ages - 1) if i == j else 0
                advanced[j][next_age] = _bounded(
                    advanced[j][next_age] + joint[i][a] * matrices[a][i][j])
    if (tuple(map(tuple, advanced)) != joint or sum(shares) != 1
            or any(sum(flows[i][j] for i in range(3)) != shares[j] for j in range(3))
            or any(sum(embedded[i] * jumps[i][j] for i in range(3)) != embedded[j]
                   for j in range(3))):
        raise ValueError('renewal equilibrium reconciliation failed')

    by_state = {}
    for i, state in enumerate('EUN'):
        tail_stay = matrices[-1][i][i]
        # Sum a * Pr(L >= a), retaining exact ages inside the open tail.
        age_sum = _bounded(sum((a + 1) * visits[i][a] for a in range(ages - 1))
                           + visits[i][-1] * (ages + tail_stay / (1 - tail_stay)))
        second_moment = _bounded(2 * age_sum - lengths[i])
        curves = {}
        for label, initial in (
                ('new_spell', (F(1),) + (F(0),) * (ages - 1)),
                ('prevalent_spell', age_weights[i])):
            survivor = list(initial)
            curve = [F(1)]
            for _ in range(horizon):
                following = [F(0)] * ages
                for a, mass in enumerate(survivor):
                    next_age = min(a + 1, ages - 1)
                    following[next_age] = _bounded(following[next_age] + mass * matrices[a][i][i])
                survivor = following
                curve.append(_bounded(sum(survivor)))
            curves[label] = curve
        by_state[state] = dict(mean_new_spell_periods=lengths[i],
                               second_moment_new_spell_periods=second_moment,
                               variance_new_spell_periods=_bounded(second_moment - lengths[i] ** 2),
                               mean_prevalent_age_periods=_bounded(age_sum / lengths[i]),
                               expected_age_class_visits_per_new_spell=visits[i],
                               conditional_age_class_weights=age_weights[i],
                               no_first_exit_probability=curves)
    return _jsonable(dict(
        schema='institutional-lab/stationary-duration-labor/v1', states='EUN',
        age_matrices=matrices, horizon=horizon,
        age_classes=[dict(minimum_age=a + 1, maximum_age=a + 1 if a < ages - 1 else None)
                     for a in range(ages)],
        embedded_jump_matrix=jumps, embedded_entry_distribution=embedded,
        mean_periods_per_jump=mean_cycle, state_shares=shares,
        state_age_class_joint=joint, implied_transition_matrix=implied,
        stationary_one_step_joint=flows, by_state=by_state,
        assumptions=[
            'Closed, time-homogeneous E/U/N semi-Markov model. A switch starts age one; a stay increments age.',
            'The final matrix repeats at every subsequent age, with positive exit probability in each state; no finite-duration censoring.',
            'The embedded jump chain is irreducible. Outputs are an invariant law, not a claim of convergence from arbitrary initial conditions.',
            'New-spell survival starts at age one. Prevalent-spell survival starts from equilibrium ages conditional on state. Both exclude returns and include step zero.'
        ],
        duration_calibration_established=False, whole_society_validated=False))
