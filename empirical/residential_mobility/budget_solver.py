"""Exact minimum cost for a declared piecewise-linear perturbation scenario.

This arithmetic solver does not estimate an uncertainty budget or its likelihood.
"""
from collections.abc import Sequence
from fractions import Fraction


def minimum_budget(segments, required_gain):
    """Minimize total allocated capacity while attaining the required gain.

    Each ordered segment is (capacity, gain_per_unit), both nonnegative exact
    int/Fraction values. Return None when the requested gain is unattainable;
    otherwise return a Fraction budget and Fraction allocations in input order.
    Equal slopes are filled in input order. Inputs are never mutated.

    Exchange argument: replacing allocation on a lower slope with available
    allocation on a higher slope cannot increase the budget needed for a gain.
    Thus fill descending slopes, using at most one partial segment. Zero slopes
    cannot help a positive requirement and are omitted. This is a continuous
    fractional optimization, not an indivisible-item knapsack.
    """
    exact = (int, Fraction)
    if type(required_gain) not in exact or required_gain < 0:
        raise ValueError('Require a nonnegative exact int/Fraction gain')
    if not isinstance(segments, Sequence) or isinstance(segments, (str, bytes)):
        raise ValueError('Require an ordered sequence of capacity/slope pairs')
    parsed = []
    for segment in segments:
        if (not isinstance(segment, Sequence) or isinstance(segment, (str, bytes))
                or len(segment) != 2):
            raise ValueError('Require capacity/slope pairs')
        if any(type(x) not in exact or x < 0 for x in segment):
            raise ValueError('Require nonnegative exact int/Fraction capacities and slopes')
        parsed.append(tuple(Fraction(x) for x in segment))
    allocations = [Fraction(0) for _ in parsed]
    remaining = Fraction(required_gain)
    for i in sorted(range(len(parsed)), key=lambda i: (-parsed[i][1], i)):
        capacity, slope = parsed[i]
        if not remaining or not slope:
            break
        amount = min(capacity, remaining / slope)
        allocations[i] = amount
        remaining -= amount * slope
    if remaining:
        return None
    return {'budget': sum(allocations, Fraction(0)), 'allocations': allocations}
