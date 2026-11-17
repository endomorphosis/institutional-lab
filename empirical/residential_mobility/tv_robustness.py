"""Exact simplex/TV sensitivity optimization, not statistical uncertainty.

The supplied radius is a deterministic perturbation budget. This module does
not estimate it, infer survey covariance, or assign confidence coverage.
"""
from fractions import Fraction


def maximize(center, values, radius):
    """Maximize sum(values[c]*p[c]) with TV(p, center) <= radius.

    Inputs must be nonempty dictionaries with identical keys, exact int/Fraction
    values, and a normalized nonnegative center. Boolean and float inputs are
    rejected. Returns a new dictionary of Fractions; ties retain insertion order.

    A single maximal-payoff category can receive all mass removed from lower
    payoff categories. Taking mass from the lowest payoff first is optimal by
    exchange: replacing any donor with an available lower-payoff donor cannot
    decrease gain. Moving t mass uses t total variation. Transfers between
    equal-payoff categories provide no gain and are omitted. This proves the
    optimizer for the unrestricted categorical simplex, not for additional
    geographic or other support constraints.
    """
    if (not isinstance(center, dict) or not isinstance(values, dict)
            or not center or center.keys() != values.keys()):
        raise ValueError('Require nonempty dictionaries with identical categories')
    if (type(radius) not in (int, Fraction)
            or any(type(x) not in (int, Fraction) for x in center.values())
            or any(type(x) not in (int, Fraction) for x in values.values())):
        raise ValueError('Require exact int/Fraction inputs, not booleans or floats')
    if not 0 <= radius <= 1:
        raise ValueError('Require radius in [0,1]')
    if any(x < 0 for x in center.values()) or sum(center.values()) != 1:
        raise ValueError('Require a normalized nonnegative center')

    result = {c: Fraction(x) for c, x in center.items()}
    destination = max(values, key=values.__getitem__)
    remaining = Fraction(radius)
    for source in sorted(values, key=values.__getitem__):
        if not remaining or values[source] == values[destination]:
            break
        amount = min(result[source], remaining)
        result[source] -= amount
        result[destination] += amount
        remaining -= amount
    return result
