"""Bound an unobserved discounted cash continuation without rerunning a world."""

from fractions import Fraction
import json

from institutional_lab.discounted_diversion import evaluate, polynomial_value

SOURCE_SHA256 = "316a6bd89fc2d9e9c1ad9fb887ee244cf2315ffb7365754eb5409dfda15a70c7"
DISCOUNTS = tuple(map(Fraction, ("0", "1/2", "9/10", "99/100", "1")))
BUDGETS = (0, 1, 3, 7)


def _validate(horizon, discount, cap):
    if type(horizon) is not int or horizon < 1 or type(cap) is not int or cap < 1:
        raise ValueError("Positive integer horizon and per-period cash cap required")
    if type(discount) is not Fraction or not 0 <= discount <= 1:
        raise ValueError("Exact discount in [0, 1] required")


def finite_tail(horizon, discount, cap, budget):
    """Maximum absolute tail value and positive cash witness (then zeros forever)."""
    _validate(horizon, discount, cap)
    if type(budget) is not int or budget < 0:
        raise ValueError("Nonnegative integer absolute cash budget required")
    full, remainder = divmod(budget, cap)
    cash = [cap] * full + ([remainder] if remainder else [])
    radius = discount**horizon * polynomial_value(cash, discount)
    return radius, cash


def cap_only_tail(horizon, discount, cap):
    """Bound for an indefinite stream with a per-period cap and no total cap."""
    _validate(horizon, discount, cap)
    if discount == 1:
        raise ValueError("Cap alone does not ensure a finite undiscounted tail")
    return cap * discount**horizon / (1 - discount)


def sign_scope(lower, upper):
    if lower > upper:
        raise ValueError("Reversed value bounds")
    if lower > 0:
        return "strict_request_for_every_tail"
    if upper < 0:
        return "strict_no_request_for_every_tail"
    if lower == 0 == upper:
        return "tie_for_every_tail"
    if lower == 0:
        return "no_tail_strictly_favors_no_request"
    if upper == 0:
        return "no_tail_strictly_favors_request"
    return "both_strict_rankings_attainable"


def describe(prefix, horizon, discount):
    breakdown = []
    for budget in BUDGETS:
        radius, witness = finite_tail(horizon, discount, 1, budget)
        bounds = prefix - radius, prefix + radius
        breakdown.append({
            "total_absolute_budget": budget,
            "tail_radius": str(radius),
            "full_value_bounds": list(map(str, bounds)),
            "sign_scope": sign_scope(*bounds),
            "maximum_tail_cash_witness_then_zeros": witness,
        })
    limit = cap_only_tail(horizon, discount, 1) if discount < 1 else None
    return {
        "discount": str(discount),
        "observed_cash_increment_pv": str(prefix),
        "first_omitted_tick_loss_to_tie": str(prefix / discount**horizon) if discount and prefix >= 0 else None,
        "finite_budget_sensitivity": breakdown,
        "cap_only_tail_radius": str(limit) if limit is not None else None,
        "cap_only_sign_scope": sign_scope(prefix - limit, prefix + limit) if limit is not None else None,
    }


def report():
    source = evaluate()
    if source["source_sha256"] != SOURCE_SHA256:
        raise ValueError("Frozen receipt source checksum mismatch")
    cases = []
    for row in source["conditions"]:
        for case in row["exit_conditions"]:
            cash = case["increment_coefficients"]
            cases.append({
                "audit_effective": row["audit_effective"],
                "exit_gate": case["exit_gate"],
                "observed_request_minus_no_request_cash": cash,
                "first_omitted_exponent": len(cash),
                "sensitivity": [
                    describe(polynomial_value(cash, discount), len(cash), discount)
                    for discount in DISCOUNTS
                ],
            })
    return {
        "schema": "institutional-lab/diversion_tail_bounds/v1",
        "receipt_source_sha256": SOURCE_SHA256,
        "evidence": "conditional sensitivity on frozen simulated receipts, not a new simulation",
        "tail_unit": "incremental cash to the fixed-onset executive, request minus no request",
        "per_period_absolute_cash_cap": 1,
        "cases": cases,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
