"""Exact one-refusal comparison under noisy enforcement and fair role resets."""

import json
from fractions import Fraction as F

from validation.reciprocal_service_persistence.assay import BENEFIT, COST, TRANSFER


def _probability(value, name):
    if type(value) not in (int, F) or not 0 <= value <= 1:
        raise ValueError(f"{name} must be an exact int or Fraction in [0, 1]")
    return F(value)


def compare(false_flag, refusal_flag, grace_periods, *, discount=F(1, 2)):
    """Start as donor with an active pact; later active donors always honor.

    The two choices only differ in the current resource cost and probability
    of entering grace. Grace keeps service obligations and rights, with no
    further enforcement decisions before permanent separation.
    """
    f = _probability(false_flag, "honoring-donor flag probability")
    s = _probability(refusal_flag, "refusing-donor flag probability")
    d = _probability(discount, "discount")
    if d == 1:
        raise ValueError("discount must be less than one")
    if type(grace_periods) is not int or grace_periods < 0:
        raise ValueError("grace periods must be a nonnegative integer")

    # Conditional on a future calendar date, each participant independently
    # has a fair role reset relative to the preceding date (roles are opposite).
    mu = F(BENEFIT - COST, 2)
    # Values as viewed immediately before a flag transitions us to grace.
    grace = mu * d * (1 - d**grace_periods) / (1 - d)
    # Solve V = mu + (1-f)*d*V + f*grace at a future fresh role draw.
    active = (mu + f * grace) / (1 - d * (1 - f))
    honor = -COST + (1 - f) * d * active + f * grace
    refuse = (1 - s) * d * active + s * grace
    gain = honor - refuse
    return {
        "false_flag_probability": f,
        "refusal_flag_probability": s,
        "discount": d,
        "future_grace_periods": grace_periods,
        "expected_net_service_per_future_active_or_grace_period": mu,
        "discounted_grace_continuation": grace,
        "discounted_active_continuation": d * active,
        "discounted_continuation_lost_on_flag": d * active - grace,
        "honor_value": honor,
        "refusal_value": refuse,
        "gain_from_honoring": gain,
        "strictly_prefers_honor": gain > 0,
    }


def report():
    return {
        "scope": "Synthetic one-refusal comparison with independent fair role resets; not a measured enforcement process.",
        "period_transfer_units": TRANSFER,
        "resource_cost_if_donor": COST,
        "avoided_overload_if_recipient": BENEFIT,
        "perfect_monitor": [compare(0, 1, t) for t in range(4)],
        "immediate_cutoff_at_twenty_percent_false_flags": [
            compare(F(1, 5), F(s, 100), 0) for s in (79, 80, 81)
        ],
        "immediate_cutoff_with_perfect_detection": [
            compare(f, 1, 0) for f in (F(8, 25), F(1, 3), F(7, 20))
        ],
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
