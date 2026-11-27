"""Budgeted service sharing at the published 50/250 split, with strict local consent."""

import json

from validation.partial_service_sharing.assay import OVERLOAD_PRICE, evaluate, matched_report

HEADROOM = (50, 250)
RESOURCE_COST = 100
MAX_ROOMY_TRANSFER = 50


def quantity(price, budget):
    """Positive integer-price gains on both sides, then maximal affordable units."""
    if any(type(value) is not int or value < 0 for value in (price, budget)):
        raise ValueError("price and budget must be nonnegative integers")
    if not RESOURCE_COST < price < OVERLOAD_PRICE:
        return 0
    return min(MAX_ROOMY_TRANSFER, budget // price)


def evaluate_offer(matched, price, budget):
    q = quantity(price, budget)
    payment = price * q
    return {
        "in_state_price_per_unit": price,
        "in_state_recipient_budget": budget,
        "roomy_state_units_transferred": q,
        "roomy_state_resource_cost": RESOURCE_COST * q,
        "roomy_state_avoided_overload_loss": OVERLOAD_PRICE * q,
        "roomy_state_payment": payment,
        "roomy_state_recipient_gain_vs_no_trade": OVERLOAD_PRICE * q - payment,
        "roomy_state_donor_gain_vs_no_trade": payment - RESOURCE_COST * q,
        "expected_combined_gain_of_oversight_swap":
            evaluate(matched, HEADROOM, q, RESOURCE_COST)["swap_loss_reduction"],
    }


def report():
    matched = matched_report()
    scenarios = {
        "zero_payment": (0, 5000),
        "indifferent_donor": (100, 5000),
        "quoted_budget_just_short": (101, 3837),
        "quoted_budget_first_gain": (101, 3838),
        "quoted_full_sharing": (101, 5050),
        "costlier_quote_same_budget": (110, 3838),
        "indifferent_recipient": (500, 25000),
    }
    return {
        "scope": "Synthetic matched replay; no empirically calibrated prices, budgets, or causal regime ranking.",
        "headroom": HEADROOM,
        "resource_cost_per_unit": RESOURCE_COST,
        "overload_loss_per_unit": OVERLOAD_PRICE,
        "maximum_roomy_state_transfer": MAX_ROOMY_TRANSFER,
        "scenarios": {
            label: evaluate_offer(matched, price, budget)
            for label, (price, budget) in scenarios.items()
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
