"""One refusal followed by continued obligations for a fixed notice period."""

import json
from fractions import Fraction as F

from validation.reciprocal_service_persistence.assay import BENEFIT, COST, TRANSFER, pact_values


def compare(persistence, discount, grace_periods, *, cost=COST, benefit=BENEFIT):
    """Compare honor forever with skip today's donation and exit after continued service."""
    if type(grace_periods) is not int or grace_periods < 0:
        raise ValueError("grace periods must be a nonnegative integer")
    baseline = pact_values(persistence, discount, cost=cost, benefit=benefit)
    a, d = baseline["same_donor_probability"], baseline["discount"]
    vd = baseline["conditional_donor_value_if_honored"]
    vr = baseline["conditional_recipient_value_if_honored"]
    first_removed = grace_periods+1
    # The symmetric two-state chain preserves its uniform mean and decays
    # deviations from it by 2a-1 on each step. Start as the donor at date 0.
    donor_prob = (1+(2*a-1)**first_removed)/2
    continuation = donor_prob*vd + (1-donor_prob)*vr
    gain = -cost + d**first_removed*continuation
    return {
        "future_periods_with_service_after_refusal": grace_periods,
        "first_period_without_service_after_refusal": first_removed,
        "donor_probability_at_first_removed_period": donor_prob,
        "conditional_removed_continuation_value_at_cutoff": continuation,
        "discounted_removed_continuation_value": d**first_removed*continuation,
        "honor_value": vd,
        "refusal_value": vd-gain,
        "gain_from_honoring": gain,
        "strictly_prefers_honor": gain > 0,
    }


def report():
    cases = {}
    for label, a, d in (("fair_role_reset", F(1, 2), F(1, 2)),
                        ("alternating_roles", 0, F(11, 20))):
        cases[label] = {
            "same_donor_probability": a,
            "discount": d,
            "witnesses": [compare(a, d, t) for t in range(4)],
        }
    return {
        "scope": "Synthetic one-refusal comparison, not actual contract enforcement, timing or outcomes.",
        "period_transfer_units": TRANSFER,
        "resource_cost_if_donor": COST,
        "avoided_overload_if_recipient": BENEFIT,
        "cases": cases,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
