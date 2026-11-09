"""Exact first passage to a cumulative state-period threshold.

This is a bounded single-person duration model, not an estimator of observed
waiting times. Counts use the same observation window as duration occupancy.
"""
from fractions import Fraction as F

from .empirical_exit_game import _jsonable
from .prevalent_duration_labor import _prevalent_inputs
from .shared_exit_game import _exact


def duration_occupancy_first_passage(initial_state, initial_age_weights,
                                     age_matrices, horizon, *, target_state, threshold):
    """Return the first observed-period count reaching ``threshold`` in a state.

    T=t means that indices 0..t-1 first contain ``threshold`` target periods.
    Thus T=1 can occur in the initial period, and endpoint index horizon is
    excluded. Returns contribute to the count, but pre-observation ages do not.
    Hit paths are absorbed; hazards condition on not having hit previously.
    Inputs share the prevalent-duration model's bounds and matrix contract.
    """
    origin, weights, matrices = _prevalent_inputs(
        initial_state, initial_age_weights, age_matrices, horizon)
    if type(target_state) is not str or target_state not in ('E', 'U', 'N'):
        raise ValueError('target state E/U/N required')
    if type(threshold) is not int or not 1 <= threshold <= 12:
        raise ValueError('integer threshold 1..12 required')
    target = 'EUN'.index(target_state)
    mass = {(origin, age, 0): weight
            for age, weight in enumerate(weights, 1) if weight}
    cumulative = F(0)
    restricted_mean = F(0)
    hit_first_moment = F(0)
    history = []

    for observed_periods in range(1, horizon + 1):
        risk = _exact(sum(mass.values(), F(0)), 'threshold risk mass', 12000)
        restricted_mean = _exact(restricted_mean + risk,
                                 'restricted threshold waiting periods', 12000)
        hit = F(0)
        next_mass = {}
        for (state, age, count), value in mass.items():
            counted = count + (state == target)
            if counted == threshold:
                hit = _exact(hit + value, 'threshold first hit mass', 12000)
                continue
            # There is no counted period at index horizon. Avoid a transition
            # after the final observation, while retaining shared validation.
            if observed_periods == horizon:
                key = (state, age, counted)
                next_mass[key] = _exact(next_mass.get(key, F(0)) + value,
                                        'threshold surviving mass', 12000)
                continue
            for destination, probability in enumerate(matrices[age - 1][state]):
                if not probability:
                    continue
                key = (destination, age + 1 if destination == state else 1, counted)
                next_mass[key] = _exact(next_mass.get(key, F(0)) + value * probability,
                                        'threshold surviving mass', 12000)
        mass = next_mass
        remaining = _exact(sum(mass.values(), F(0)), 'threshold remaining mass', 12000)
        cumulative = _exact(cumulative + hit, 'threshold cumulative hit mass', 12000)
        hit_first_moment = _exact(hit_first_moment + observed_periods * hit,
                                  'threshold hit first moment', 12000)
        if (hit + remaining != risk or cumulative + remaining != 1 or
                any(value <= 0 or not 0 <= count < threshold
                    for (_, _, count), value in mass.items())):
            raise ValueError('threshold first passage conservation failed')
        history.append(dict(
            observed_periods=observed_periods, at_risk_mass=risk,
            first_hit_mass=hit, cumulative_hit_mass=cumulative,
            not_yet_hit_mass=remaining,
            conditional_hit_hazard=(_exact(hit / risk, 'threshold hit hazard', 12000)
                                    if risk else None)))

    censored = _exact(1 - cumulative, 'threshold right censored mass', 12000)
    if restricted_mean != hit_first_moment + horizon * censored:
        raise ValueError('threshold waiting time conservation failed')
    return _jsonable(dict(
        schema='institutional-lab/duration-occupancy-first-passage/v1',
        initial_state=initial_state, initial_age_weights=weights, horizon=horizon,
        target_state=target_state, threshold=threshold,
        first_passage_history=history, hit_by_horizon_mass=cumulative,
        right_censored_mass=censored,
        restricted_expected_observed_periods=restricted_mean,
        conditional_expected_hit_periods=(
            _exact(hit_first_moment / cumulative, 'conditional threshold hit periods', 12000)
            if cumulative else None),
        period_accounting='T=t means that indices 0..t-1 first contain the threshold number of target-state periods. The initial period counts; the endpoint at horizon and pre-observation elapsed periods do not. Returns add cumulative periods.',
        hazard_accounting='At-risk mass is P(T>=t), before counting period t-1. First-hit mass is P(T=t); its ratio to at-risk mass is the conditional hazard. A zero risk set gives null, not zero.',
        censoring_accounting='Right-censored mass is P(T>horizon), not the probability of never reaching the threshold. Restricted expected observed periods is E[min(T,horizon)]; the conditional mean includes only paths hitting within the horizon and is null when none do.',
        limitations=[
            'Initial spell ages and age-specific transition matrices are stipulated, not estimated from individual histories or aggregate CPS flows.',
            'The threshold counts cumulative occupation including returns, not an uninterrupted spell, a first exit, an endpoint state, or a job duration.',
            'Censoring denotes the finite model observation window; no observed-data censoring correction or extrapolation beyond that window is performed.',
            'These are single-person model probabilities, not population count distributions, sampling errors, parameter uncertainty, causal effects, empirical validation, or a formal proof.']))
