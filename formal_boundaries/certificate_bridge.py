"""Exact runtime checks for the independent Lean StabilityLimits layer.

This file does not establish a bound on simulator rewards. A supplied bound is
an explicit mathematical contract, not evidence that the current ABM satisfies it.
"""
from fractions import Fraction
from math import lcm


def exact(x):
    if isinstance(x, bool) or not isinstance(x, (int, Fraction)):
        raise TypeError('Only exact integers/Fraction accepted, not float')
    return Fraction(x)


def discounted_certificate(prefix_gap, discount, horizon, reward_lower=None, reward_upper=None):
    gap, delta = exact(prefix_gap), exact(discount)
    if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon < 0:
        raise ValueError('horizon must be a nonnegative integer')
    if not 0 <= delta < 1:
        raise ValueError('discount must be in [0,1)')
    if reward_lower is None or reward_upper is None:
        return {'status': 'not_certified', 'reason': 'No explicit per-period reward bounds supplied'}
    lo, hi = exact(reward_lower), exact(reward_upper)
    if hi < lo:
        raise ValueError('reward interval is reversed')
    width = hi - lo
    tail_bound = width * delta**horizon / (1-delta)
    scale = lcm(gap.denominator, width.denominator)
    G, C = int(gap*scale), int(width*scale)
    a, b = delta.numerator, delta.denominator
    certified = G >= 0 and b*C*a**horizon < G*b**horizon*(b-a)
    assert certified == (tail_bound < gap)
    return {'status': 'certified_conditional_on_reward_contract' if certified else 'not_certified',
            'scope': 'All finite continuations; infinite limit requires convergence/limit bridge',
            'prefix_gap': str(gap), 'tail_bound': str(tail_bound),
            'reward_lower': str(lo), 'reward_upper': str(hi),
            'reward_contract_verified_against_simulator': False,
            'lean_parameters': {'a': a, 'b': b, 'cap': C, 'g': G, 'q': 1, 'H': horizon},
            'reward_unit_denominator': scale}


def finite_regret(base, deviation_payoffs):
    base = exact(base)
    return max([Fraction(0)] + [exact(p)-base for p in deviation_payoffs])


def observed_bounds_hold(rewards, lower, upper):
    """Only a finite trace check; never a universal future-reward bound."""
    lo, hi = exact(lower), exact(upper)
    if hi < lo:
        raise ValueError('reward interval is reversed')
    return all(lo <= exact(r) <= hi for r in rewards)


def linear_discounted_certificate(prefix_gap, discount, horizon,
                                  adverse_intercept=None, adverse_slope=None):
    """Conditional all-finite-tail certificate with adverse width A+B*t.

    This is a difference envelope, not automatically a per-arm absolute bound.
    If both arms are in ±(I+G*t), pass A=2I,B=2G. Nothing here verifies that
    inventory conservation bounds repeated receipts, issuance, or capital gains.
    """
    gap, delta = exact(prefix_gap), exact(discount)
    if not isinstance(horizon, int) or isinstance(horizon, bool) or horizon < 0:
        raise ValueError('horizon must be a nonnegative integer')
    if not 0 <= delta < 1:
        raise ValueError('discount must be in [0,1)')
    if adverse_intercept is None or adverse_slope is None:
        return {'status': 'not_certified', 'reason': 'No explicit linear adverse-reward envelope supplied'}
    A, B = exact(adverse_intercept), exact(adverse_slope)
    if A < 0 or B < 0:
        raise ValueError('linear-envelope intercept and slope must be nonnegative')
    tail_bound = delta**horizon*((A+B*horizon)/(1-delta)+B*delta/(1-delta)**2)
    scale = lcm(gap.denominator, A.denominator, B.denominator)
    g, ai, bi = int(gap*scale), int(A*scale), int(B*scale)
    a, b = delta.numerator, delta.denominator
    lhs = b*a**horizon*((b-a)*(ai+bi*horizon)+a*bi)
    rhs = g*b**horizon*(b-a)**2
    certified = g >= 0 and lhs < rhs
    assert certified == (tail_bound < gap)
    return {'status': 'certified_conditional_on_linear_reward_contract' if certified else 'not_certified',
            'scope': 'All finite continuations; infinite limit requires convergence/limit bridge',
            'prefix_gap': str(gap), 'tail_bound': str(tail_bound),
            'adverse_intercept': str(A), 'adverse_slope': str(B),
            'reward_contract_verified_against_simulator': False,
            'lean_parameters': {'a': a, 'b': b, 'A': ai, 'B': bi, 'g': g, 'q': 1, 'H': horizon},
            'reward_unit_denominator': scale}
