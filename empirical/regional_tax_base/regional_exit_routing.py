"""Fiscal exposure in a one-origin, two-destination exit-discipline experiment."""

import json

from empirical.regional_tax_base.replay import HOUSE, MANUAL
from empirical.regional_tax_base.same_roll_levy_bounds import _exact


def _classify(lo, hi):
    """Classify the deviation-minus-restraint private payoff interval."""
    if hi < 0:
        return "strict_restraint"
    if lo > 0:
        return "strict_deviation"
    if lo == hi == 0:
        return "tie"
    if hi == 0:
        return "weak_restraint"
    if lo == 0:
        return "weak_deviation"
    return "routing_dependent"


def assay(moves, inside_slots, outside_slots, *, pool_share, origin_weight,
          exposure_per_move, owner_value_per_capacity, nonfiscal_loss_per_move, gain):
    """Sharp integer-route bounds, conditional on the specified completed moves.

    All movers are jointly interchangeable across feasible slots. No moves
    occur under the restrained baseline. Exposure is eligible taxable capacity
    that follows one completed move. Private-value conversion and other
    continuation losses are separately stipulated, not inferred from taxes.
    """
    if any(type(x) is not int or x < 0 for x in (moves, inside_slots, outside_slots)):
        raise ValueError("moves and route slots must be nonnegative integers")
    if moves > inside_slots + outside_slots:
        raise ValueError("completed moves exceed joint slot capacity")
    p, w, e, k, other, g = map(_exact, (pool_share, origin_weight, exposure_per_move,
                                       owner_value_per_capacity, nonfiscal_loss_per_move, gain))
    if not (0 <= p <= 1 and 0 <= w <= 1 and min(e, k, other, g) >= 0):
        raise ValueError("invalid pool parameters or owner-value assumptions")

    ylo = max(0, moves - inside_slots)
    yhi = min(moves, outside_slots)
    base_capacity = e * (1 - p) * moves
    capacity_premium = e * p * w
    initial_owner_loss = k * base_capacity + other * moves
    owner_premium = k * capacity_premium
    loss_lo, loss_hi = (initial_owner_loss + owner_premium * y for y in (ylo, yhi))
    payoff_lo, payoff_hi = g - loss_hi, g - loss_lo
    if owner_premium:
        # Strict restraint requires loss > gain; floor is exact even for
        # negative numbers when restraint already beats deviation with y=0.
        required = max(ylo, (g - initial_owner_loss) // owner_premium + 1)
    else:
        required = ylo if initial_owner_loss > g else yhi + 1
    return {
        "completed_incremental_moves": moves,
        "inside_outside_slots": (inside_slots, outside_slots),
        "outside_moves_bounds": (ylo, yhi),
        "endpoint_allocations_inside_outside": ((moves - ylo, ylo), (moves - yhi, yhi)),
        "origin_public_capacity_loss_bounds": (
            base_capacity + capacity_premium * ylo, base_capacity + capacity_premium * yhi
        ),
        "owner_continuation_loss_bounds": (loss_lo, loss_hi),
        "owner_deviation_advantage_bounds": (payoff_lo, payoff_hi),
        "minimum_feasible_outside_moves_for_strict_restraint": required if required <= yhi else None,
        "classification": _classify(payoff_lo, payoff_hi),
    }


def report():
    common = dict(pool_share="2/5", origin_weight="3/8", exposure_per_move=1,
                  owner_value_per_capacity=1, nonfiscal_loss_per_move=0, gain=70)
    return {
        "documented_pool_rule_not_private_value": {
            "manual": MANUAL, "house_research": HOUSE,
            "contribution_rate_of_eligible_ci_growth": "2/5",
        },
        "synthetic_inputs": common,
        "scope": "Three jurisdictions; fixed incremental completed moves; no estimated private value or household exit response.",
        "scenarios": {
            "mostly_inside_feasible": assay(100, 80, 50, **common),
            "mostly_outside_required": assay(100, 20, 110, **common),
            "either_outcome_feasible": assay(100, 50, 80, **common),
            "zero_private_link_control": assay(100, 50, 80, **(common | {"owner_value_per_capacity": 0})),
            "no_pool_control": assay(100, 50, 80, **(common | {"pool_share": 0})),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
