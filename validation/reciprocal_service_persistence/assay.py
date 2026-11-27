"""Exact no-cash public-trigger experiment; same role marginals, different paths."""

import json
from fractions import Fraction as F

from validation.voluntary_service_sharing.assay import OVERLOAD_PRICE, RESOURCE_COST, quantity

# The prior one-shot fixture's first gain at the lowest strictly acceptable price.
TRANSFER = quantity(101, 3838)
COST = TRANSFER * RESOURCE_COST
BENEFIT = TRANSFER * OVERLOAD_PRICE


def _exact(value, label):
    if type(value) not in (int, F):
        raise ValueError(f"{label} must be an integer or Fraction")
    return F(value)


def pact_values(persistence, discount, *, cost=COST, benefit=BENEFIT):
    """Values if service is performed; immediate refusal is worth zero to the donor."""
    a = _exact(persistence, "persistence")
    d = _exact(discount, "discount")
    c = _exact(cost, "cost")
    b = _exact(benefit, "benefit")
    if not (0 <= a <= 1 and 0 <= d < 1 and c > 0 and b >= 0):
        raise ValueError("require persistence in [0,1], discount in [0,1), cost > 0, benefit >= 0")
    stay = 1-d*a
    switch = d*(1-a)
    det = (stay+switch)*(stay-switch)
    donor = (switch*b-stay*c)/det
    recipient = (stay*b-switch*c)/det
    return {
        "same_donor_probability": a,
        "discount": d,
        "conditional_donor_value_if_honored": donor,
        "conditional_recipient_value_if_honored": recipient,
        "conditional_donor_value_if_refused": F(0),
        "donor_prefers_honor_strictly": donor > 0,
        "donor_indifferent": donor == 0,
        "stationary_donor_probability": F(1, 2),
        "stationary_payoff_per_host_per_period_if_honored": (b-c)/2,
    }


def report():
    return {
        "scope": "Synthetic no-cash bilateral pact; not a calibrated trigger, cost, or political comparison.",
        "transfer_units_each_period": TRANSFER,
        "donor_resource_cost": COST,
        "recipient_avoided_overload_loss": BENEFIT,
        "cases_at_half_discount": {
            label: pact_values(a, F(1, 2))
            for label, a in (("alternate", 0), ("independent", F(1, 2)),
                             ("indifferent", F(3, 4)), ("persistent", F(9, 10)),
                             ("permanent_assignment", 1))
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
