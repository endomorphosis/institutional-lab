"""Exact finite-window cumulative first-hit times jointly with endpoint state.

This opt-in stipulated duration model preserves post-hit transitions. Endpoint
conditioning selects complete model paths, not an intervention or estimator.
"""
from fractions import Fraction as F

from .empirical_exit_game import _jsonable
from .prevalent_duration_labor import _prevalent_inputs
from .shared_exit_game import _exact


def _first_passage_summary(hits, censored):
    """Summarize a normalized exact finite-window law, including censoring."""
    if sum(hits, F(0)) + censored != 1 or min([censored, *hits]) < 0:
        raise ValueError('endpoint first passage law conservation failed')
    cumulative = F(0)
    restricted = F(0)
    first_moment = F(0)
    history = []
    for t, hit in enumerate(hits, 1):
        risk = _exact(1 - cumulative, 'endpoint threshold risk mass', 12000)
        cumulative = _exact(cumulative + hit, 'endpoint cumulative hit mass', 12000)
        restricted = _exact(restricted + risk, 'endpoint restricted waiting periods', 12000)
        first_moment = _exact(first_moment + t * hit, 'endpoint hit first moment', 12000)
        history.append(dict(
            observed_periods=t, at_risk_mass=risk, first_hit_mass=hit,
            cumulative_hit_mass=cumulative,
            not_yet_hit_mass=_exact(1 - cumulative, 'endpoint not yet hit mass', 12000),
            conditional_hit_hazard=(
                _exact(hit / risk, 'endpoint threshold hit hazard', 12000)
                if risk else None)))
    if restricted != first_moment + len(hits) * censored:
        raise ValueError('endpoint threshold waiting time conservation failed')
    return dict(
        first_passage_history=history, hit_by_horizon_mass=cumulative,
        right_censored_mass=censored,
        restricted_expected_observed_periods=restricted,
        conditional_expected_hit_periods=(
            _exact(first_moment / cumulative, 'endpoint conditional hit periods', 12000)
            if cumulative else None))


def duration_endpoint_occupancy_first_passage(
        initial_state, initial_age_weights, age_matrices, horizon, *, target_state, threshold):
    """Return the joint first-hit/endpoint law and endpoint-conditioned histories.

    T=t counts indices 0..t-1; X_h is the state at index horizon. All h
    transitions are taken, including after a hit, but X_h is never counted.
    The first-hit label is fixed once set. A null label means T>h, not T=infinity.
    Bounds and age resets match the existing prevalent-duration model.
    """
    origin, weights, matrices = _prevalent_inputs(
        initial_state, initial_age_weights, age_matrices, horizon)
    if type(target_state) is not str or target_state not in ('E', 'U', 'N'):
        raise ValueError('target state E/U/N required')
    if type(threshold) is not int or not 1 <= threshold <= 12:
        raise ValueError('integer threshold 1..12 required')
    target = 'EUN'.index(target_state)
    # First-hit zero is an internal not-yet-hit label. After hitting, the count
    # is capped: later counts cannot change T or the state/age transition law.
    mass = {(origin, age, 0, 0): weight
            for age, weight in enumerate(weights, 1) if weight}
    for t in range(1, horizon + 1):
        next_mass = {}
        for (state, age, count, first_hit), value in mass.items():
            counted = count if first_hit else count + (state == target)
            hit = first_hit or (t if counted == threshold else 0)
            for destination, probability in enumerate(matrices[age - 1][state]):
                if not probability:
                    continue
                key = (destination, age + 1 if destination == state else 1, counted, hit)
                next_mass[key] = _exact(
                    next_mass.get(key, F(0)) + value * probability,
                    'joint endpoint first passage mass', 12000)
        mass = next_mass
        if (sum(mass.values(), F(0)) != 1 or
                any(value <= 0 or not 0 <= count <= min(t, threshold)
                    or (hit and not (threshold <= hit <= t and count == threshold))
                    or (not hit and count >= threshold)
                    for (_, _, count, hit), value in mass.items())):
            raise ValueError('joint endpoint first passage conservation failed')

    # Column zero holds right-censored mass; columns 1..h hold first hits.
    by_state = [[F(0)] * (horizon + 1) for _ in range(3)]
    for (state, _, _, hit), value in mass.items():
        by_state[state][hit] = _exact(
            by_state[state][hit] + value, 'joint endpoint first hit probability', 12000)
    endpoint = [_exact(sum(row, F(0)), 'first passage endpoint share', 12000)
                for row in by_state]
    pooled = [_exact(sum((row[t] for row in by_state), F(0)),
                     'pooled endpoint first hit probability', 12000)
              for t in range(horizon + 1)]
    if sum(endpoint) != 1:
        raise ValueError('first passage endpoint conservation failed')
    summary = _first_passage_summary(pooled[1:], pooled[0])

    conditional_names = {
        'first_passage_history': 'conditional_first_passage_history',
        'hit_by_horizon_mass': 'conditional_hit_by_horizon_mass',
        'right_censored_mass': 'conditional_right_censored_mass',
        'restricted_expected_observed_periods': 'conditional_restricted_expected_observed_periods',
        'conditional_expected_hit_periods': 'conditional_expected_hit_periods',
    }
    by_endpoint = []
    for state, (probability, row) in enumerate(zip(endpoint, by_state)):
        if probability:
            conditional = [_exact(value / probability,
                                  'conditional endpoint first hit probability', 12000)
                           for value in row]
            conditional_summary = _first_passage_summary(conditional[1:], conditional[0])
        else:
            conditional_summary = dict.fromkeys(conditional_names)
        by_endpoint.append(dict(
            endpoint_state='EUN'[state], endpoint_mass=probability,
            **{conditional_names[key]: value for key, value in conditional_summary.items()}))

    joint = [dict(first_hit_periods=t or None, endpoint_state='EUN'[state], mass=row[t])
             for t in [*range(1, horizon + 1), 0]
             for state, row in enumerate(by_state) if row[t]]
    return _jsonable(dict(
        schema='institutional-lab/duration-endpoint-occupancy-first-passage/v1',
        initial_state=initial_state, initial_age_weights=weights, horizon=horizon,
        target_state=target_state, threshold=threshold,
        joint_distribution=joint, endpoint_shares=endpoint, by_endpoint=by_endpoint,
        **summary,
        period_accounting='T=t means indices 0..t-1 first contain the threshold number of target periods. Counts include the initial period and returns, but exclude endpoint index horizon and pre-observation elapsed periods. All horizon transitions, including those after first hits, determine the endpoint.',
        conditioning_accounting='Endpoint rows condition on the state at index horizon, including both hit and right-censored paths. All conditional fields are null at zero endpoint probability. Conditional expected hit periods further conditions on T<=horizon and is null if no path hits. Endpoint conditioning is not causal and its histories need not be prefix-consistent across different horizons.',
        hazard_accounting='In the pooled history, at-risk mass is P(T>=t) and the hazard is P(T=t | T>=t). Endpoint histories instead report P(T>=t | X_h=s) and P(T=t | T>=t, X_h=s). A zero risk set gives a null hazard. Endpoint-conditioned hazards use future information and are not prospective transition hazards.',
        censoring_accounting='A null first_hit_periods label means T>horizon, not never hitting. Joint masses with this label sum to right_censored_mass. Restricted expected observed periods is E[min(T,horizon)], and endpoint rows condition this expectation on X_h=s. No infinite-horizon probability or unrestricted mean is inferred.',
        limitations=[
            'Initial spell ages and age-specific transition matrices are stipulated, not estimated from individual histories or aggregate CPS flows.',
            'Cumulative occupation counts include returns and are not uninterrupted spell lengths, first-exit times, or job durations.',
            'Endpoint conditioning selects complete model paths; it is not an intervention, a causal effect, or a correction for observational selection or censoring.',
            'These are single-person model probabilities, not observed population variability, sampling errors, parameter uncertainty, empirical validation, or a formal proof.']))
