"""Capped local-rate feedback: a one-vintage gap need not persist."""

import json

from empirical.regional_tax_base.hennepin_levy_calibration import CITIES, SOURCES
from empirical.regional_tax_base.same_roll_levy_bounds import _exact


def assay(local, distribution, target, ceiling, initial_prior_rate, periods):
    """Follow a fixed postshock tax roll with an exact lagged local rate.

    The only state that updates is the applied local rate. D may exceed B for
    boundary tests, but duration classifications are issued only for D <= B.
    """
    b, d, t, c, q = map(_exact, (local, distribution, target, ceiling, initial_prior_rate))
    if type(periods) is not int or periods < 2:
        raise ValueError("report at least two periods")
    if b <= 0 or min(d, t, c, q) < 0 or q > c or c*d > t:
        raise ValueError("invalid nonnegative capped-rate domain")
    paths = []
    for period in range(1, periods + 1):
        shared = d*q
        required = (t-shared)/b
        applied = min(c, required)
        local_levy = b*applied
        support = shared+local_levy
        paths.append({
            "period": period,
            "prior_local_rate": q,
            "distribution_levy": shared,
            "required_local_rate": required,
            "applied_local_rate": applied,
            "local_levy": local_levy,
            "total_supported": support,
            "shortfall": t-support,
        })
        q = applied

    if t > c*(b+d):
        outcome = "persistent"
    elif d > b:
        outcome = "no_duration_claim_distribution_exceeds_local"
    elif paths[0]["shortfall"] > 0:
        outcome = "first_period_only"
    else:
        outcome = "never_short"
    return {
        "local_capacity": b,
        "distribution_capacity": d,
        "target_levy": t,
        "hypothetical_local_rate_ceiling": c,
        "uncapped_fixed_point_rate": t/(b+d),
        # If positive, this is the subsequent stationary gap. A zero value
        # by itself does not rule out oscillating shortfalls when D > B.
        "shortfall_if_both_rates_at_ceiling": max(0, t-c*(b+d)),
        "duration_classification": outcome,
        "path": paths,
    }


def report():
    local_fraction, distribution_fraction, bump = map(_exact, ("0.99", "0.92", "0.01"))
    results = {}
    for city in CITIES:
        b, d, t, q = (city.local_capacity, city.distribution_capacity, city.certified_levy,
                      city.prior_local_rate)
        baseline_rate = (t-q*d)/b
        ceiling = baseline_rate+bump
        results[city.name] = {
            "unrounded_no_shock_reference_rate": baseline_rate,
            "no_shock_control": assay(b, d, t, ceiling, q, 4),
            "persistent_capacity_shock": assay(b*local_fraction, d*distribution_fraction, t, ceiling, q, 4),
        }
    return {
        "scope": "Published Hennepin baseline inputs; synthetic fixed postshock rolls and rate ceilings.",
        "sources": SOURCES,
        "scenario": {
            "local_capacity_retain_fraction": local_fraction,
            "distribution_capacity_retain_fraction": distribution_fraction,
            "extra_local_rate_ceiling": bump,
        },
        "city_results": results,
        "distribution_dominates_counterexample": assay(1, 2, 9, 4, 2, 6),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
