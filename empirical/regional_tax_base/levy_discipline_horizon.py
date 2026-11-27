"""Discount verified transient and stationary levy gaps without inferring owner exposure."""

import json
from fractions import Fraction as F

from empirical.regional_tax_base.capped_lagged_levy import report as fiscal_paths
from empirical.regional_tax_base.same_roll_levy_bounds import _exact


def tail_weight(discount, horizon):
    """Weight on a stationary tail when the first period has weight one."""
    q = _exact(discount)
    if not 0 <= q <= 1:
        raise ValueError("discount must be in [0, 1]")
    if horizon is None:
        if q == 1:
            raise ValueError("the undiscounted infinite tail has no finite weight")
        return q/(1-q)
    if type(horizon) is not int or horizon < 1:
        raise ValueError("horizon must be a positive number of periods")
    if q == 1:
        return F(horizon-1)
    return q * (1-q**(horizon-1))/(1-q)


def first_strict_overtake(transient, first, annual_tail, discount, search_through):
    """First horizon (including the first period) beating the transient total.

    Uses monotonicity; absence through the search limit does not imply
    absence at a longer horizon.
    """
    a, b, g, q = map(_exact, (transient, first, annual_tail, discount))
    if type(search_through) is not int or search_through < 1:
        raise ValueError("search limit must be a positive number of periods")
    if min(a, b, g) < 0:
        raise ValueError("shortfalls must be nonnegative")
    fits = lambda h: b + g*tail_weight(q, h) > a
    if not fits(search_through):
        return None
    lo, hi = 1, search_through
    while lo < hi:
        m = (lo+hi)//2
        if fits(m):
            hi = m
        else:
            lo = m+1
    return lo


def assess(first, annual_tail, discount_bounds, horizon, owner_exposure_bounds, gain):
    """Compare private gain with exposure times the public funding loss.

    Endpoints are sharp for a rectangular nonnegative parameter set. An
    index of one is a modeling choice, not ownership or incidence evidence.
    """
    b, g, ql, qh, kl, kh, v = map(_exact, (
        first, annual_tail, *discount_bounds, *owner_exposure_bounds, gain,
    ))
    if min(b, g, v) < 0 or not (0 <= ql <= qh <= 1 and 0 <= kl <= kh):
        raise ValueError("invalid loss or parameter bounds")
    wl, wh = tail_weight(ql, horizon), tail_weight(qh, horizon)
    public = b + g*wl, b + g*wh
    owner = kl*public[0], kh*public[1]
    low, high = v-owner[1], v-owner[0]
    if high < 0:
        outcome = "strict_restraint"
    elif low > 0:
        outcome = "strict_deviation"
    elif low == high == 0:
        outcome = "tie"
    elif high == 0:
        outcome = "weak_restraint"
    elif low == 0:
        outcome = "weak_deviation"
    else:
        outcome = "parameter_dependent"
    return {
        "discounted_public_loss_bounds": public,
        "private_loss_bounds": owner,
        "deviation_advantage_bounds": (low, high),
        "outcome": outcome,
    }


def report():
    fiscal = fiscal_paths()["city_results"]
    a_path = fiscal["Minneapolis"]["persistent_capacity_shock"]
    b_path = fiscal["Brooklyn Center"]["persistent_capacity_shock"]
    if (a_path["duration_classification"], b_path["duration_classification"]) != (
            "first_period_only", "persistent"):
        raise ValueError("fiscal paths no longer certify the assumed gap profiles")
    a = a_path["path"][0]["shortfall"]
    b = b_path["path"][0]["shortfall"]
    g = b_path["shortfall_if_both_rates_at_ceiling"]
    if not (a > b >= 0 and g > 0):
        raise ValueError("the report requires a larger first-period transient gap")

    def cases(q, h, owner, gain):
        return {
            city: assess(initial, tail, q, h, owner, gain)
            for city, initial, tail in (("Minneapolis", a, 0), ("Brooklyn Center", b, g))
        }

    def ranks(q):
        q = _exact(q)
        return {
            "first_strict_reversal_through_256_periods": first_strict_overtake(a, b, g, q, 256),
            "infinite_horizon_ranks_durable_above_transient":
                b+g*tail_weight(q, None) > a if q < 1 else None,
        }

    return {
        "scope": "Synthetic city fiscal paths; private gain, exposure and horizon are assumptions.",
        "transient_first_gap": a,
        "durable_first_gap": b,
        "durable_stationary_tail_gap": g,
        "infinite_horizon_rank_switch_discount": (a-b)/(a-b+g),
        "horizon_search": {q: ranks(q) for q in ("0.95", "0.97", "0.98", "0.99", "1")},
        "private_gain": 3_000_000,
        "private_choices": {
            "30_periods_at_99pct_unit_exposure": cases((".99", ".99"), 30, (1, 1), 3_000_000),
            "45_periods_at_99pct_unit_exposure": cases((".99", ".99"), 45, (1, 1), 3_000_000),
            "45_periods_at_99pct_zero_exposure": cases((".99", ".99"), 45, (0, 0), 3_000_000),
            "45_periods_at_99pct_exposure_uncertain_80_to_100pct":
                cases((".99", ".99"), 45, (".8", 1), 3_000_000),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
