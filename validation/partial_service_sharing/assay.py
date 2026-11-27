"""Charge actual bounded transfers in the matched receiving-welfare replay."""

import json
from fractions import Fraction as F

from validation.matched_exit_oversight.assay import report as matched_report
from validation.receiving_headroom_welfare.assay import BASE, DESTINATIONS, SWAP, TOTAL_HEADROOM

OVERLOAD_PRICE = 500


def service_ledger(incoming, headroom, cap):
    """Send unused units to the other host, never more than its excess."""
    if (len(incoming) != 2 or len(headroom) != 2 or
            any(type(v) not in (int, F) or v < 0 for v in (*incoming, *headroom)) or
            type(cap) is not int or cap < 0):
        raise ValueError("nonnegative exact service quantities and integer cap required")
    spare = [max(0, h-n) for h, n in zip(headroom, incoming)]
    overload = [max(0, n-h) for h, n in zip(headroom, incoming)]
    sent = [min(cap, spare[0], overload[1]), min(cap, spare[1], overload[0])]
    return {
        "sent_by_destination": dict(zip(DESTINATIONS, sent)),
        "residual_overload": dict(zip(DESTINATIONS, (overload[0]-sent[1], overload[1]-sent[0]))),
    }


def _check_price(price):
    if type(price) not in (int, F) or not 0 <= price <= OVERLOAD_PRICE:
        raise ValueError("transfer price must be exact and within [0, overload price]")


def evaluate(matched, headroom, cap, price):
    _check_price(price)
    results = {}
    for name in (BASE, SWAP):
        arm = matched["arms"][name]
        overflow = transfers = F(0)
        for state, row in arm["worlds"].items():
            arrivals = matched["matched_worlds"][state]["destination_masses_if_extraction"]
            incoming = [arrivals[d] if row["executive_choice"] == "extract" else 0
                        for d in DESTINATIONS]
            out = service_ledger(incoming, headroom, cap)
            overflow += F(sum(out["residual_overload"].values()), 2)
            transfers += F(sum(out["sent_by_destination"].values()), 2)
        origin_loss = arm["mean_resident_loss"]
        results[name] = {
            "mean_residual_overload": overflow,
            "mean_service_units_sent": transfers,
            "origin_loss": origin_loss,
            "host_overload_loss": OVERLOAD_PRICE*overflow,
            "shared_service_resource_loss": price*transfers,
            "combined_accounted_loss": origin_loss+OVERLOAD_PRICE*overflow+price*transfers,
            "oversight_resource_cost_separate": arm["mean_oversight_resource_cost"],
        }
    a, s = results[BASE], results[SWAP]
    return {"arms": results, "swap_loss_reduction": a["combined_accounted_loss"]-s["combined_accounted_loss"]}


def minimum_uniform_cap(price):
    """Fixed 50/200 loads and combined headroom 300: equality does not count."""
    _check_price(price)
    if price >= 200:
        return None
    return 51 + int(F(15000, OVERLOAD_PRICE-price))


def report():
    matched = matched_report()
    cost_grid = (0, 100, 199, 200, 250)
    cases = (("original_50_250_no_sharing", (50, 250), 0, 0),
             ("50_250_free_tie", (50, 250), 30, 0),
             ("50_250_first_free_gain", (50, 250), 31, 0),
             ("extreme_split_costly_first_uniform_gain", (0, 300), 88, 100),
             ("extreme_split_full_sharing_tie", (0, 300), 100, 200))
    return {
        "scope": "Synthetic fixed-admissions comparison, not evidence of actual service sharing.",
        "total_headroom": TOTAL_HEADROOM,
        "overload_loss_per_unit": OVERLOAD_PRICE,
        "minimum_strict_uniform_cap_by_price": {p: minimum_uniform_cap(p) for p in cost_grid},
        "witnesses": {name: {"headroom": split, "cap": c, "price": k,
                             **evaluate(matched, split, c, k)} for name, split, c, k in cases},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
