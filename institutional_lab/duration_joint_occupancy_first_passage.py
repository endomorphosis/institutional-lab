"""Exact paired first-hit times for two cumulative state-period thresholds.

This separate opt-in API uses stipulated prevalent-duration transitions. It
retains first-hit labels through returns and later observations, not empirical
histories or independent draws from the two marginal first-passage laws.
"""
from fractions import Fraction as F

from .duration_endpoint_occupancy_first_passage import _first_passage_summary
from .empirical_exit_game import _jsonable
from .prevalent_duration_labor import _prevalent_inputs
from .shared_exit_game import _exact


def duration_joint_occupancy_first_passage(
        initial_state, initial_age_weights, age_matrices, horizon, *,
        target_states, thresholds):
    """Return the exact joint first-hit law of two distinct E/U/N states.

    Each T_i=t counts indices 0..t-1, including returns but not elapsed initial
    age or endpoint X_h. A null hit time means T_i>h, not infinity. Both labels
    are immutable after hitting. Inputs retain the prevalent model's bounds;
    each threshold is an integer in 1..12, even if it exceeds the horizon.
    """
    origin, weights, matrices = _prevalent_inputs(
        initial_state, initial_age_weights, age_matrices, horizon)
    if (type(target_states) not in (list, tuple) or len(target_states) != 2 or
            any(type(state) is not str or state not in ('E', 'U', 'N')
                for state in target_states) or target_states[0] == target_states[1]):
        raise ValueError('two distinct target states E/U/N required')
    if (type(thresholds) not in (list, tuple) or len(thresholds) != 2 or
            any(type(k) is not int or not 1 <= k <= 12 for k in thresholds)):
        raise ValueError('two integer thresholds 1..12 required')
    targets = tuple('EUN'.index(state) for state in target_states)
    thresholds = tuple(thresholds)
    # Zero first-hit labels mean not yet hit internally. Counts cap at their
    # threshold after hitting; transitions still use the current state and age.
    mass = {(origin, age, (0, 0), (0, 0)): weight
            for age, weight in enumerate(weights, 1) if weight}
    for t in range(1, horizon + 1):
        next_mass = {}
        for (state, age, counts, hits), value in mass.items():
            counted = tuple(counts[i] if hits[i] else counts[i] + (state == targets[i])
                            for i in range(2))
            first_hits = tuple(hits[i] or (t if counted[i] == thresholds[i] else 0)
                               for i in range(2))
            # Only h-1 transitions affect h counted observations. A transition
            # after the last counted period cannot change either first-hit time.
            transitions = ((state, F(1)),) if t == horizon else enumerate(matrices[age - 1][state])
            for destination, probability in transitions:
                if not probability:
                    continue
                next_age = (age if t == horizon else
                            age + 1 if destination == state else 1)
                key = (destination, next_age, counted, first_hits)
                next_mass[key] = _exact(
                    next_mass.get(key, F(0)) + value * probability,
                    'joint cumulative first passage mass', 12000)
        mass = next_mass
        if (sum(mass.values(), F(0)) != 1 or
                any(value <= 0 or sum(counts) > t or
                    (hits[0] != 0 and hits[0] == hits[1]) or
                    any(not 0 <= counts[i] <= min(t, thresholds[i]) or
                        (hits[i] and not (thresholds[i] <= hits[i] <= t and
                                          counts[i] == thresholds[i])) or
                        (not hits[i] and counts[i] >= thresholds[i]) for i in range(2))
                    for (_, _, counts, hits), value in mass.items())):
            raise ValueError('joint cumulative first passage conservation failed')

    law = {}
    for (_, _, _, hits), value in mass.items():
        law[hits] = _exact(law.get(hits, F(0)) + value,
                           'joint first hit probability', 12000)
    marginal_laws = [[F(0)] * (horizon + 1) for _ in range(2)]
    status = {(a, b): F(0) for a in (False, True) for b in (False, True)}
    for hits, value in law.items():
        for i in range(2):
            marginal_laws[i][hits[i]] = _exact(
                marginal_laws[i][hits[i]] + value, 'marginal first hit probability', 12000)
        flags = tuple(bool(hit) for hit in hits)
        status[flags] = _exact(status[flags] + value, 'joint threshold hit status mass', 12000)
    if sum(law.values(), F(0)) != 1 or sum(status.values(), F(0)) != 1:
        raise ValueError('joint first hit law conservation failed')
    marginals = [dict(target_state=target_states[i], threshold=thresholds[i],
                      **_first_passage_summary(row[1:], row[0]))
                 for i, row in enumerate(marginal_laws)]
    both = status[True, True]
    for i, marginal in enumerate(marginals):
        other_hit = marginals[1 - i]['hit_by_horizon_mass']
        marginal['conditional_hit_by_horizon_given_other_hit'] = (
            _exact(both / other_hit, 'hit given other threshold hit probability', 12000)
            if other_hit else None)
    hit_probabilities = [row['hit_by_horizon_mass'] for row in marginals]
    lower = _exact(max(F(0), sum(hit_probabilities, F(0)) - 1), 'joint hit lower bound', 12000)
    upper = min(hit_probabilities)
    covariance = _exact(both - hit_probabilities[0] * hit_probabilities[1],
                        'threshold hit indicator covariance', 12000)
    if not lower <= both <= upper:
        raise ValueError('joint hit bounds failed')
    # Integer hits are ordered first, then the finite-window censoring label.
    ordered = sorted(law, key=lambda pair: tuple(hit or horizon + 1 for hit in pair))
    return _jsonable(dict(
        schema='institutional-lab/duration-joint-occupancy-first-passage/v1',
        initial_state=initial_state, initial_age_weights=weights, horizon=horizon,
        target_states=tuple(target_states), thresholds=thresholds,
        joint_distribution=[dict(first_hit_periods=tuple(hit or None for hit in pair), mass=law[pair])
                            for pair in ordered],
        marginals=marginals,
        hit_status_distribution=[dict(hit_by_horizon=flags, mass=value)
                                 for flags, value in status.items()],
        both_hit_by_horizon_mass=both,
        both_hit_frechet_bounds=(lower, upper),
        hit_indicator_covariance=covariance,
        period_accounting='Each T_i=t first reaches its cumulative threshold in indices 0..t-1. The initial period and returns count, but elapsed pre-observation age and endpoint index horizon do not. Only horizon-1 transitions affect positive-horizon counts. First-hit labels never change after hitting, even through later departures and returns.',
        conditioning_accounting='Marginal histories are unconditional over the stipulated initial-age mixture. At-risk mass is P(T_i>=t), and conditional_hit_hazard is P(T_i=t | T_i>=t), null for an empty risk set. Conditional expected hit periods means E[T_i | T_i<=horizon], null if no path hits. conditional_hit_by_horizon_given_other_hit conditions on the other threshold being reached within the same window, including paths that miss this threshold; it is null if that conditioning event has zero probability. This is model-path selection, not a causal or prospective transition probability.',
        censoring_accounting='A null entry in first_hit_periods means that threshold has T_i>horizon, not T_i=infinity. The two entries censor separately, and null/null means neither was reached within the window. Restricted expected observed periods is E[min(T_i,horizon)]. No infinite-horizon probability or unrestricted waiting-time mean is inferred.',
        association_accounting='Hit-status probabilities include all four pairs, including zeros. The Frechet interval [max(0,p1+p2-1), min(p1,p2)] bounds the both-hit mass using only the marginal hit probabilities; it need not be attainable under the duration model. Hit-indicator covariance is P(both hit)-p1*p2, not covariance of hit times. Independent marginal draws do not recover this joint path law.',
        limitations=[
            'Initial spell ages and age-specific transition matrices are stipulated, not estimated from individual histories or aggregate CPS flows.',
            'Cumulative exposure includes returns and is not an uninterrupted spell length, first-exit time, or job duration.',
            'Censoring is finite-model-window bookkeeping, not an observed-data censoring correction. Neither conditional probabilities nor associations identify causal effects.',
            'These are single-person model probabilities, not observed population variability, sampling errors, parameter uncertainty, empirical validation, or a formal proof.']))
