"""Sharp duration and residual-wait moments conditional on exact survival.

This is a stationary-renewal identification calculation, not an estimator.
The finite prefix, exit rate and any hard duration cap are stipulated inputs.
"""
from fractions import Fraction as F

from .duration_curve_identification import identify_duration_from_prevalent_survival
from .duration_identification import _witness
from .empirical_exit_game import _jsonable


def _moments(pairs, mean, curve):
    """Check a sparse compatible law and measure its exact moments."""
    h = len(curve) - 1
    witness = _witness(pairs, mean, h)
    if tuple(witness['prevalent_no_first_exit_probability']) != curve:
        raise ValueError('moment witness does not reproduce the entire survival prefix')
    masses = [(row['duration'], row['probability']) for row in witness['new_spell_pmf']]
    second = sum(d*d*p for d, p in masses)
    residual_second = sum(max(d-h, 0)**2*p for d, p in masses)
    wait = (second + mean) / (2*mean)
    conditional = ((residual_second / mean + curve[-1]) / (2*curve[-1])
                   if curve[-1] else None)
    if conditional is not None and wait != sum(curve[:-1]) + curve[-1]*conditional:
        raise ValueError('residual-wait tail-sum reconciliation failed')
    values = dict(new_spell_second_moment=second,
                  new_spell_variance=second - mean*mean,
                  prevalent_mean_transitions_until_first_exit=wait,
                  conditional_mean_additional_transitions=conditional)
    if any(value is not None and value < 0 for value in values.values()):
        raise ValueError('a duration moment is negative')
    return dict(**witness, moments=values)


def duration_moment_bounds(exit_probability, survival, maximum_duration=None):
    """Sharp second-moment, variance and residual-wait bounds from R(0..h).

    Inputs and compatibility use identify_duration_from_prevalent_survival:
    h=1..12, exact int/Fraction probabilities, optional hard positive-integer
    duration cap, and 128-bit input budgets. T is the number of future
    transitions until first exit, so R(t)=Pr(T>t) and E[T]=sum R(t).

    With a positive residual and no cap, all returned upper bounds are
    unbounded. Null upper endpoints do not denote zero or missing data.
    Finite-mean laws can have infinite second moments; sparse witnesses here
    have finite support and prove arbitrarily large *finite* moment values.
    """
    identified = identify_duration_from_prevalent_survival(
        exit_probability, survival, maximum_duration=maximum_duration)
    mean = F(identified['mean_new_spell_periods'])
    curve = tuple(map(F, identified['supplied_prevalent_survival']))
    h, residual = len(curve)-1, curve[-1]
    early = [(row['duration'], F(row['probability']))
             for row in identified['identified_new_spell_pmf_prefix']]
    tail = identified['remaining_new_spell_tail']
    a = F(tail['probability'])
    lower_pairs = [(row['duration'], F(row['probability']))
                   for row in identified['lower_attaining_witness']['new_spell_pmf']]
    lower = _moments(lower_pairs, mean, curve)
    unbounded = residual > 0 and maximum_duration is None
    output_witnesses = dict(lower_attaining_witness=lower)
    if residual == 0:
        upper = lower
        output_witnesses['upper_attaining_witness'] = upper
    else:
        # b = E[(L-h)+] = a*(E[L | L>=h]-h), strictly positive.
        b = mean*residual

        def tail_law(support):
            high = b / (support-h)
            return _moments(early + [(h, a-high), (support, high)], mean, curve)

        if unbounded:
            tail_mean = F(tail['conditional_mean_duration'])
            support = max(h+2, -(-tail_mean.numerator // tail_mean.denominator))
            witnesses = [tail_law(support), tail_law(2*support-h)]
            if not all(witnesses[0]['moments'][key] < witnesses[1]['moments'][key]
                       for key in lower['moments']):
                raise ValueError('unbounded-family moments must increase')
            output_witnesses['unbounded_family_examples'] = witnesses
            # E[L^2] = sum_{l<h} l^2 p_l + a h^2 + b*(K+h).
            output_witnesses['unbounded_family'] = dict(
                minimum_integer_support=max(h+1, -(-tail_mean.numerator // tail_mean.denominator)),
                tail_base_duration=h, tail_total_mass=a,
                high_duration_mass_numerator=b,
                second_moment_slope_in_high_duration=b,
                second_moment_intercept=sum(d*d*p for d, p in early) + a*h*h + b*h)
            upper = None
        else:
            upper = tail_law(maximum_duration)
            output_witnesses['upper_attaining_witness'] = upper
    bounds = {}
    for key, lo in lower['moments'].items():
        if lo is None:
            bounds[key] = None  # Conditioning event T>h is impossible.
            continue
        hi = None if unbounded else upper['moments'][key]
        if hi is not None and hi < lo:
            raise ValueError('upper moment bound is below the lower bound')
        bounds[key] = dict(lower=lo, upper=hi,
                           upper_kind='unbounded' if unbounded else 'finite',
                           lower_attained=True, upper_attained=None if unbounded else True)
    for witness in output_witnesses.get('unbounded_family_examples', []):
        if any(witness['moments'][key] < row['lower'] for key, row in bounds.items()):
            raise ValueError('unbounded-family witness is below a lower bound')
    if maximum_duration is not None:
        for witness in (lower, upper):
            if any(row['duration'] > maximum_duration for row in witness['new_spell_pmf']):
                raise ValueError('moment witness violates the hard duration cap')
    return _jsonable(dict(
        schema='institutional-lab/duration-moment-identification/v1',
        stationary_exit_probability=1/mean, mean_new_spell_periods=mean,
        supplied_horizon=h, supplied_prevalent_survival=curve,
        maximum_duration=maximum_duration,
        conditioning_event='no_first_exit_through_supplied_horizon',
        conditioning_probability=residual,
        restricted_mean_transitions_through_horizon=sum(curve[:-1]),
        bounds=bounds, **output_witnesses,
        assumptions=[
            'The supplied exact curve is equilibrium prevalent first-exit survival, not newly entered spell survival or endpoint retention after returns.',
            'The new-spell law has positive-integer lengths and finite mean 1/e. A finite mean does not require a finite variance or finite prevalent expected wait.',
            'T counts future transitions until first exit and R(t)=Pr(T>t). Conditional additional wait is E[T-h | T>h]; it is null when R(h)=0.',
            'A finite hard duration cap is a support assumption, not observation censoring or an observed sample maximum. Without a cap and with R(h)>0, the reported upper bounds are unbounded even among finite-support laws.',
            'All finite endpoints are attained by the supplied compatible witnesses. Unbounded upper bounds use null endpoints and null attainment, not a finite upper optimizer.',
            'Moment ranges are marginal. Their values are linked by exact affine identities and cannot be chosen independently. No sampling model, calibration, demographic fairness, or causal intervention is established.',
            'The algebra and exact runtime witness checks are not a new machine-checked formal proof.'
        ], empirical_data_used=False, duration_calibration_established=False,
        sampling_uncertainty_quantified=False, whole_society_validated=False))
