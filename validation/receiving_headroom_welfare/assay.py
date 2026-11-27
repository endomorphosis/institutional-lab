"""Add receiving-resident welfare to the matched accountability witness."""

import json
from fractions import Fraction as F

from validation.matched_exit_oversight.assay import report as matched_report

BASE = "same_state_oversight"
SWAP = "swapped_oversight"
DESTINATIONS = ("b", "c")
TOTAL_HEADROOM = 300


def evaluate(matched, headroom, burden):
    """Hold moves and choices fixed; bill each overflow unit to current hosts.

    The burden is an assumed common utility loss per overload unit,
    affecting incumbent destination residents, not the movers' utilities.
    """
    if (not isinstance(headroom, (tuple, list)) or len(headroom) != 2
            or any(type(h) is not int or h < 0 for h in headroom)):
        raise ValueError("two nonnegative integer headrooms required")
    if type(burden) not in (int, F) or burden < 0:
        raise ValueError("a nonnegative exact overload burden is required")
    results = {}
    for name in (BASE, SWAP):
        arm = matched["arms"][name]
        overflow = {d: F(0) for d in DESTINATIONS}
        per_state = {}
        for state, row in arm["worlds"].items():
            destination_loads = matched["matched_worlds"][state]["destination_masses_if_extraction"]
            incoming = {d: destination_loads[d] if row["executive_choice"] == "extract" else F(0)
                        for d in DESTINATIONS}
            local = {d: max(F(0), incoming[d]-h) for d, h in zip(DESTINATIONS, headroom)}
            for d in DESTINATIONS:
                overflow[d] += local[d]/2
            per_state[state] = {"incoming": incoming, "overload": local}
        host = {d: burden*overflow[d] for d in DESTINATIONS}
        origin = arm["mean_resident_loss"]
        results[name] = {
            "states": per_state,
            "mean_origin_resident_loss": origin,
            "mean_host_incumbent_loss": host,
            "mean_host_overload": overflow,
            "combined_resident_loss": origin+sum(host.values()),
            "oversight_resource_cost_separate": arm["mean_oversight_resource_cost"],
        }
    return results


def partition_envelope(matched, total, burden):
    """All cost pairs with this fixed integer aggregate headroom."""
    if type(total) is not int or not 0 <= total <= 10_000:
        raise ValueError("total headroom must be an integer in [0,10000]")
    candidates = []
    for b in range(total+1):
        outcome = evaluate(matched, (b, total-b), burden)
        a, s = outcome[BASE], outcome[SWAP]
        incremental = sum(s["mean_host_overload"].values())-sum(a["mean_host_overload"].values())
        savings = a["combined_resident_loss"]-s["combined_resident_loss"]
        candidates.append((savings, incremental, b))
    a, z = min(candidates), max(candidates)
    return {
        "number_of_splits": len(candidates),
        "swap_sign_counts": {"reduces": sum(t[0] > 0 for t in candidates),
                             "ties": sum(t[0] == 0 for t in candidates),
                             "increases": sum(t[0] < 0 for t in candidates)},
        "swap_combined_loss_reduction_bounds": [a[0], z[0]],
        "swap_additional_overload_bounds": [min(t[1] for t in candidates), max(t[1] for t in candidates)],
        "headroom_attaining_loss_reduction_bounds": [[a[2], total-a[2]], [z[2], total-z[2]]],
    }


def report():
    matched = matched_report()
    origin_advantage = (matched["arms"][BASE]["mean_resident_loss"]-
                        matched["arms"][SWAP]["mean_resident_loss"])
    bounds = partition_envelope(matched, TOTAL_HEADROOM, 500)
    lo, hi = bounds["swap_additional_overload_bounds"]
    return {
        "scope": "Synthetic host-service burden stress test; no measured host costs or strategic feedback.",
        "total_headroom": TOTAL_HEADROOM,
        "illustrative_common_overload_burden": 500,
        "swap_origin_loss_reduction": origin_advantage,
        "all_splits_at_500": bounds,
        "strict_swap_advantage_all_splits_below_burden": origin_advantage/hi,
        "strict_swap_disadvantage_all_splits_above_burden": origin_advantage/lo,
        "witnesses_at_500": {k: {"headroom": h, "arms": evaluate(matched, h, 500)}
                             for k, h in (("balanced", (150, 150)), ("uneven", (50, 250)))},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
