"""Sharp prevalent first-exit bounds under a stipulated renewal exit rate.

This covers all positive-integer, finite-mean spell laws, not just the
12-age constant-tail schedules in stationary_duration_labor. Not an estimator.
"""
from fractions import Fraction as F

from .empirical_exit_game import _jsonable
from .shared_exit_game import _exact


def _witness(pairs, mean, horizon):
    """A sparse new-spell law and its length-biased residual survival."""
    masses = {}
    for duration, mass in pairs:
        if mass:
            masses[duration] = masses.get(duration, F(0)) + mass
    if (min(masses) < 1 or min(masses.values()) < 0 or sum(masses.values()) != 1
            or sum(d * mass for d, mass in masses.items()) != mean):
        raise ValueError('duration witness does not match the required mean')
    curve = [sum(max(d - t, 0) * mass for d, mass in masses.items()) / mean
             for t in range(horizon + 1)]
    return dict(new_spell_pmf=[dict(duration=d, probability=mass)
                              for d, mass in sorted(masses.items())],
                prevalent_no_first_exit_probability=curve)


def prevalent_survival_bounds(exit_probability, horizon=12, maximum_duration=None):
    """Sharp bounds on Pr(no first exit in t future transitions), t=0..h.

    The starting spell is sampled at equilibrium conditional on its state.
    A stationary aggregate exit rate e implies E[L]=1/e. L includes its
    first occupied period, so survival at t is E[(L-t)+]/E[L]. Supply an
    exact rate in (0,1] and optionally a positive integer maximum duration.
    The cap is an additional assumption, not right-censoring or an estimate.
    """
    e = _exact(exit_probability, 'exit probability', 128)
    if not 0 < e <= 1:
        raise ValueError('exit probability must be in (0,1]')
    if type(horizon) is not int or not 0 <= horizon <= 12:
        raise ValueError('integer horizon 0..12 required')
    mean = 1 / e
    if maximum_duration is not None:
        if (type(maximum_duration) is not int or maximum_duration < 1
                or maximum_duration.bit_length() > 128):
            raise ValueError('maximum duration must be a positive 128-bit integer')
        if maximum_duration < mean:
            raise ValueError('maximum duration is incompatible with mean 1/e')
    floor = mean.numerator // mean.denominator
    ceil = floor + (mean.denominator != 1)
    lower_witness = _witness(((floor, floor + 1 - mean),
                              (floor + 1, mean - floor)), mean, horizon)
    lower = [max(F(0), 1 - t * e) for t in range(horizon + 1)]
    if maximum_duration is None:
        upper = [F(1)] + [1 - e] * horizon
        attained = [True] + [t == 1 or e == 1 for t in range(1, horizon + 1)]
        # One finite member of a family approaching the upper supremum as
        # support H tends to infinity. It is not an attaining upper law.
        support = max(ceil, horizon + 1, 2)
        label = 'upper_approach_example'
    else:
        support = maximum_duration
        upper = [F(1)] + [F(0) if support == 1 else
                 (1 - e) * F(max(support - t, 0), support - 1)
                 for t in range(1, horizon + 1)]
        attained = [True] * (horizon + 1)
        label = 'upper_attaining_witness'
    tail_mass = F(0) if support == 1 else (mean - 1) / (support - 1)
    upper_witness = _witness(((1, 1 - tail_mass), (support, tail_mass)), mean, horizon)
    if lower_witness['prevalent_no_first_exit_probability'] != lower:
        raise ValueError('lower sharpness witness failed')
    actual = upper_witness['prevalent_no_first_exit_probability']
    if (any(not lo <= value <= hi for lo, value, hi in zip(lower, actual, upper))
            or (maximum_duration is not None and actual != upper)):
        raise ValueError('upper sharpness witness failed')
    return _jsonable(dict(
        schema='institutional-lab/prevalent-survival-bounds/v1',
        stationary_exit_probability=e, mean_new_spell_periods=mean,
        horizon=horizon, maximum_duration=maximum_duration,
        lower=lower, upper_supremum=upper,
        lower_attained=[True] * (horizon + 1), upper_attained=attained,
        lower_attaining_witness=lower_witness, **{label: upper_witness},
        assumptions=[
            'Equilibrium renewal sampling within one state, with positive-integer spell lengths and finite mean 1/e. Absorbing states are excluded.',
            'Survival excludes every first exit, including paths that later return. This is not endpoint retention or newly entered spell survival.',
            'The optional maximum duration is a hard support restriction, not a follow-up horizon or right-censoring boundary.',
            'Bounds cover all such duration laws, a larger class than the 12-age constant-tail schedule API. Pointwise sharp bounds are not an unconstrained box of possible survival curves.'
        ], duration_calibration_established=False, sampling_uncertainty_quantified=False,
        whole_society_validated=False))
