"""Separate cutting a levy target from restoring the ability to fund it."""

import json
from dataclasses import dataclass
from fractions import Fraction as F

from empirical.regional_tax_base.hennepin_levy_calibration import CITIES
from empirical.regional_tax_base.same_roll_levy_bounds import _exact


@dataclass(frozen=True)
class Roll:
    local: F | int | str
    distribution: F | int | str
    ceiling: F | int | str
    prior_rate: F | int | str
    benchmark: F | int | str


def assay(roll, first_target):
    """Change the first target only; restore the common target in period two."""
    b, d, c, q, t, goal = map(_exact, (
        roll.local, roll.distribution, roll.ceiling, roll.prior_rate, roll.benchmark, first_target,
    ))
    if b <= 0 or min(d, c, q, t) < 0 or q > c or d*c > t or not d*q <= goal <= t:
        raise ValueError("outside the nonnegative two-period target domain")

    old_shared = d*q
    initial_cap = c*b+old_shared
    local_rate = min(c, (goal-old_shared)/b)
    support = b*local_rate+old_shared
    next_shared = d*local_rate
    restored_limit = c*b+next_shared
    restored_support = min(t, restored_limit)
    if t <= c*b:
        threshold = old_shared
    elif t > c*(b+d):
        threshold = None
    else:  # Here d > 0.
        threshold = old_shared+b*(t-c*b)/d
        if threshold > t:
            threshold = None  # No permissible first target ≤ benchmark suffices.

    return {
        "common_benchmark": t,
        "first_certified_target": goal,
        "first_shared_levy": old_shared,
        "first_rate_limited_ceiling": initial_cap,
        "first_applied_rate": local_rate,
        "first_levy_support": support,
        "first_gap_to_own_target": goal-support,
        "first_gap_to_common_benchmark": t-support,
        "second_shared_levy": next_shared,
        "second_rate_limited_ceiling": restored_limit,
        "second_levy_support_at_restored_target": restored_support,
        "second_gap_to_restored_target": t-restored_support,
        "minimum_permitted_first_target_for_full_second_period": threshold,
    }


def report():
    synthetic = Roll(100, 20, ".5", ".3", 58)
    no_pool = Roll(100, 0, ".5", ".3", 58)
    m = next(city for city in CITIES if city.name == "Minneapolis")
    ceiling = (m.certified_levy-m.distribution_capacity*m.prior_local_rate)/m.local_capacity+F(1, 100)
    anchor = Roll(F(99, 100)*m.local_capacity, F(92, 100)*m.distribution_capacity,
                  ceiling, m.prior_local_rate, m.certified_levy)
    base = assay(anchor, m.certified_levy)
    cut = base["first_levy_support"]
    threshold = base["minimum_permitted_first_target_for_full_second_period"]
    return {
        "scope": "One hypothetical first-period target reset with the identical roll and fixed ceiling.",
        "synthetic_inputs": vars(synthetic),
        "synthetic_cases": {
            "hold_target": assay(synthetic, 58),
            "match_available_levy": assay(synthetic, 56),
            "last_target_with_full_recovery": assay(synthetic, 46),
            "deeper_cut_reopens_gap": assay(synthetic, 45),
        },
        "no_pool_control": {
            "hold_target": assay(no_pool, 58),
            "cut_target": assay(no_pool, 45),
        },
        "minneapolis_baseline_hypothetical_only": {
            "inputs": vars(anchor),
            "hold_target": base,
            "match_available_levy": assay(anchor, cut),
            "last_target_with_full_recovery": assay(anchor, threshold),
            "one_million_below_threshold": assay(anchor, threshold-1_000_000),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
