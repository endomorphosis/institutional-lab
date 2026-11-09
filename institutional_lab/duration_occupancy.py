"""Exact cumulative labor-state occupation counts in a bounded duration model."""
from fractions import Fraction as F

from .empirical_exit_game import _jsonable
from .prevalent_duration_labor import _prevalent_inputs
from .shared_exit_game import _exact


def _duration_occupancy_mass(origin, weights, matrices, horizon):
    """Propagate validated inputs, retaining the endpoint for later conditioning."""
    mass = {(origin, age, (0, 0, 0)): weight
            for age, weight in enumerate(weights, 1) if weight}
    for step in range(1, horizon + 1):
        next_mass = {}
        for (state, age, counts), value in mass.items():
            counted = tuple(count + (i == state) for i, count in enumerate(counts))
            for destination, probability in enumerate(matrices[age - 1][state]):
                if not probability:
                    continue
                key = (destination, age + 1 if destination == state else 1, counted)
                next_mass[key] = _exact(next_mass.get(key, F(0)) + value * probability,
                                        'duration occupancy mass', 12000)
        mass = next_mass
        if (sum(mass.values(), F(0)) != 1 or
                any(value <= 0 or sum(counts) != step
                    for (_, _, counts), value in mass.items())):
            raise ValueError('duration occupancy conservation failed')

    return mass


def _occupancy_summary(distribution, horizon):
    """Summarize one normalized exact count law, conditional or unconditional."""
    means = [_exact(sum((counts[i] * value for counts, value in distribution.items()), F(0)),
                    'expected state periods', 12000) for i in range(3)]
    covariance = [
        [_exact(sum((counts[i] * counts[j] * value
                     for counts, value in distribution.items()), F(0)) - means[i] * means[j],
                'state period covariance', 12000) for j in range(3)] for i in range(3)]
    tails = [
        [_exact(sum((value for counts, value in distribution.items() if counts[i] >= threshold),
                    F(0)), 'state period tail probability', 12000)
         for threshold in range(horizon + 1)] for i in range(3)]
    if (sum(means) != horizon or any(sum(row) != 0 for row in covariance)
            or any(covariance[i][i] < 0 for i in range(3))):
        raise ValueError('duration occupancy moment conservation failed')
    return dict(
        occupancy_distribution=[dict(state_periods=counts, mass=value)
                                for counts, value in sorted(distribution.items())],
        expected_state_periods=means, state_period_covariance=covariance,
        probability_at_least_state_periods=tails)


def duration_occupancy_distribution(initial_state, initial_age_weights, age_matrices, horizon):
    """Return the joint E/U/N period-count law, moments and marginal tails.

    Counts include indices 0..horizon-1, not the endpoint at horizon. Spell age
    is retained in the internal state, so returns reset age without resetting
    cumulative counts. Inputs obey the prevalent-duration model's bounds.
    """
    origin, weights, matrices = _prevalent_inputs(
        initial_state, initial_age_weights, age_matrices, horizon)
    mass = _duration_occupancy_mass(origin, weights, matrices, horizon)
    distribution = {}
    endpoint = [F(0)] * 3
    for (state, _, counts), value in mass.items():
        distribution[counts] = _exact(distribution.get(counts, F(0)) + value,
                                      'occupation count probability', 12000)
        endpoint[state] = _exact(endpoint[state] + value, 'endpoint share', 12000)
    summary = _occupancy_summary(distribution, horizon)
    return _jsonable(dict(
        schema='institutional-lab/duration-occupancy/v1', initial_state=initial_state,
        initial_age_weights=weights, horizon=horizon,
        **summary, endpoint_shares=endpoint,
        period_accounting='E/U/N order. Counts sum occupancy at indices 0..horizon-1: initial period included, endpoint excluded. Returns add periods without restarting the cumulative count.',
        tail_accounting='E/U/N rows; entry k is the probability of at least k counted periods in that state, for k=0..horizon. These are marginal tails, not independent events.',
        covariance_accounting='E/U/N rows and columns. Covariance is over the exact stipulated path and initial-age mixture; diagonal entries are variances, not sampling-error estimates.',
        limitations=[
            'Initial spell ages and age-specific transition matrices are stipulated, not estimated from individual histories or aggregate CPS flows.',
            'Occupation counts include returns and differ from uninterrupted spell duration, number of exits, endpoint membership, and pre-observation elapsed duration.',
            'This is a single-person model law, not a population count distribution; no independence across people or observed cohort variability is inferred.',
            'Exact model probabilities are not empirical validation, uncertainty in estimated parameters, causal effects, or a formal proof.']))


def duration_endpoint_occupancy_distribution(initial_state, initial_age_weights, age_matrices, horizon):
    """Return cumulative count laws conditioned on the state at index horizon.

    Unlike separate count and endpoint marginals, the joint law preserves their
    dependence. Conditioning describes model paths, not an intervention. All
    conditional fields are null when an endpoint has zero probability.
    """
    origin, weights, matrices = _prevalent_inputs(
        initial_state, initial_age_weights, age_matrices, horizon)
    mass = _duration_occupancy_mass(origin, weights, matrices, horizon)
    by_state = [{} for _ in range(3)]
    for (state, _, counts), value in mass.items():
        by_state[state][counts] = _exact(by_state[state].get(counts, F(0)) + value,
                                        'joint endpoint occupation probability', 12000)
    endpoint = [_exact(sum(distribution.values(), F(0)), 'endpoint share', 12000)
                for distribution in by_state]
    if sum(endpoint) != 1:
        raise ValueError('duration endpoint occupancy conservation failed')

    conditional_fields = ('occupancy_distribution', 'expected_state_periods',
                          'state_period_covariance', 'probability_at_least_state_periods')
    by_endpoint = []
    for state, (probability, distribution) in enumerate(zip(endpoint, by_state)):
        if probability:
            conditional = {counts: _exact(value / probability,
                                          'conditional occupation probability', 12000)
                           for counts, value in distribution.items()}
            if sum(conditional.values(), F(0)) != 1:
                raise ValueError('conditional duration occupancy conservation failed')
            summary = _occupancy_summary(conditional, horizon)
        else:
            summary = dict.fromkeys(conditional_fields)
        by_endpoint.append(dict(endpoint_state='EUN'[state], endpoint_mass=probability,
                                **{'conditional_' + key: value for key, value in summary.items()}))

    joint = [dict(state_periods=counts, endpoint_state='EUN'[state], mass=value)
             for counts, state, value in sorted(
                 (counts, state, value) for state, distribution in enumerate(by_state)
                 for counts, value in distribution.items())]
    return _jsonable(dict(
        schema='institutional-lab/duration-endpoint-occupancy/v1',
        initial_state=initial_state, initial_age_weights=weights, horizon=horizon,
        joint_distribution=joint, endpoint_shares=endpoint, by_endpoint=by_endpoint,
        period_accounting='E/U/N order. Counts cover indices 0..horizon-1, including the initial period and excluding the conditioning endpoint at horizon. Returns add cumulative periods.',
        conditioning_accounting='Each conditional law divides the joint count/endpoint mass by the probability of that endpoint. Zero-probability endpoints have null conditional fields. Endpoint membership is not first-exit destination or uninterrupted survival.',
        limitations=[
            'Initial spell ages and age-specific transition matrices are stipulated, not estimated from individual histories or aggregate CPS flows.',
            'Endpoint conditioning selects model paths and is not an intervention, a causal effect, or a correction for observational selection.',
            'These are single-person model laws, not population count distributions, observed cohort variability, parameter uncertainty, or sampling-error estimates.',
            'Counts include returns, not pre-observation elapsed periods, and are not uninterrupted spell lengths or job durations.',
            'Exact conditional probabilities and software checks are not empirical validation or a formal proof.']))
