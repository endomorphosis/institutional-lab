"""Exact finite-prefix identification in a stipulated stationary renewal model.

Inputs are prevalent first-exit probabilities, not new-spell survival or
endpoint retention. Compatibility is conditional mathematics, not a data fit.
"""
from fractions import Fraction as F

from .duration_identification import _witness
from .empirical_exit_game import _jsonable
from .shared_exit_game import _exact


def identify_duration_from_prevalent_survival(
        exit_probability, survival, maximum_duration=None):
    """Identify a spell-law prefix and sharp next-step survival bounds.

    ``survival`` is R(0..h), h=1..12, for an equilibrium prevalent spell.
    Every exact input must be an int or Fraction within a 128-bit budget.
    Raise ValueError if no positive-integer finite-mean law with E[L]=1/e
    reproduces the entire prefix (and optional hard duration cap).
    """
    e = _exact(exit_probability, 'exit probability', 128)
    if not 0 < e <= 1:
        raise ValueError('exit probability must be in (0,1]')
    if type(survival) not in (tuple, list) or not 2 <= len(survival) <= 13:
        raise ValueError('survival must be a list or tuple for horizons 0..h, h=1..12')
    curve = tuple(_exact(x, 'survival probability', 128) for x in survival)
    if any(not 0 <= x <= 1 for x in curve):
        raise ValueError('survival probabilities must be in [0,1]')
    if curve[0] != 1 or curve[1] != 1 - e:
        raise ValueError('stationary survival requires R(0)=1 and R(1)=1-e')
    if maximum_duration is not None:
        if (type(maximum_duration) is not int or maximum_duration < 1
                or maximum_duration.bit_length() > 128):
            raise ValueError('maximum duration must be a positive 128-bit integer')
    h = len(curve) - 1
    drops = tuple(curve[t-1] - curve[t] for t in range(1, h+1))
    if min(drops) < 0 or any(a < b for a, b in zip(drops, drops[1:])):
        raise ValueError('survival must be nonincreasing and discretely convex')
    residual, last_drop = curve[-1], drops[-1]
    if last_drop == 0 and residual != 0:
        raise ValueError('a positive flat terminal segment has no finite-mean continuation')
    # Second differences identify all probabilities for durations below h.
    # Keep zeros in the identified prefix; sparse witnesses omit them.
    identified = [(t, (drops[t-1] - drops[t]) / e) for t in range(1, h)]
    tail_mass = last_drop / e
    tail_mean = h + residual / last_drop if last_drop else None
    if tail_mean is None:
        tail_pairs = []
    else:
        floor = tail_mean.numerator // tail_mean.denominator
        tail_pairs = [(floor, tail_mass * (floor + 1 - tail_mean)),
                      (floor + 1, tail_mass * (tail_mean - floor))]
    lower_witness = _witness(identified + tail_pairs, 1/e, h+1)
    if maximum_duration is not None and any(
            row['duration'] > maximum_duration for row in lower_witness['new_spell_pmf']):
        raise ValueError('maximum duration is incompatible with the survival prefix')
    lower = max(F(0), residual - last_drop)
    if residual == 0:
        upper, attained = F(0), True
        upper_witness = lower_witness
        label = 'upper_attaining_witness'
    else:
        if maximum_duration is None:
            # A finite example from a family that approaches R(h) as support
            # grows. It is deliberately not labelled an attaining law.
            support = max(h + 2, (tail_mean.numerator + tail_mean.denominator - 1)
                          // tail_mean.denominator)
            upper, attained = residual, False
            label = 'upper_approach_example'
        else:
            support = maximum_duration
            upper = residual * F(support - h - 1, support - h)
            attained = True
            label = 'upper_attaining_witness'
        high_mass = residual / (e * (support - h))
        upper_witness = _witness(identified + [(h, tail_mass - high_mass),
                                             (support, high_mass)], 1/e, h+1)
    # Guard the constructive sufficiency and endpoint claims in optimized
    # Python as well; these are runtime checks, not formal certificates.
    for witness in (lower_witness, upper_witness):
        actual = witness['prevalent_no_first_exit_probability']
        if tuple(actual[:-1]) != curve or not lower <= actual[-1] <= upper:
            raise ValueError('constructed duration law does not reproduce the prefix or bounds')
    if lower_witness['prevalent_no_first_exit_probability'][-1] != lower:
        raise ValueError('lower attaining witness failed')
    actual_upper = upper_witness['prevalent_no_first_exit_probability'][-1]
    if (attained and actual_upper != upper) or (not attained and actual_upper >= upper):
        raise ValueError('upper attainment claim failed')
    return _jsonable(dict(
        schema='institutional-lab/duration-curve-identification/v1',
        stationary_exit_probability=e, mean_new_spell_periods=1/e,
        supplied_horizon=h, supplied_prevalent_survival=curve,
        maximum_duration=maximum_duration, compatible=True,
        identified_new_spell_pmf_prefix=[dict(duration=d, probability=p)
                                         for d, p in identified],
        identified_new_spell_survival=[dict(at_least_duration=t, probability=d/e)
                                       for t, d in enumerate(drops, 1)],
        remaining_new_spell_tail=dict(at_least_duration=h, probability=tail_mass,
                                      conditional_mean_duration=tail_mean),
        next_step=dict(horizon=h+1, lower=lower, upper_supremum=upper,
                       lower_attained=True, upper_attained=attained),
        lower_attaining_witness=lower_witness, **{label: upper_witness},
        assumptions=[
            'The exact supplied curve is stipulated equilibrium prevalent first-exit survival, not new-spell survival or endpoint retention after returns.',
            'Positive-integer finite-mean new-spell lengths have mean 1/e. Absorbing states are excluded. Compatibility does not establish stationarity in data.',
            'The identified masses and remaining conditional mean are conditional on the entire supplied prefix. A witness is an existence construction, not an estimated or preferred duration law.',
            'An optional maximum duration is a hard support restriction, not a censoring horizon. Uncapped positive next-step upper endpoints are unattained suprema.',
            'Exact equality is required; noisy measured curves need a separate measurement and inference model. These checks supply no sampling intervals or formal proof certificate.'
        ], duration_calibration_established=False, sampling_uncertainty_quantified=False,
        whole_society_validated=False))
