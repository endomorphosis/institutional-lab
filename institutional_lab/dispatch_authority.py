"""Exact protected-reservation dispatch with matched funding and clock authority."""

import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json

from .protected_exit_fallback import (
    CHOICES, ROUTES, canonical, margin4, profiles, ticket_grid,
)

AUTHORITIES = ("origin", "host")
MODES = ("late", "reserve", "on_call")


def accepted_parameters(treasury, reserve, on_call, z_loss, host_gain):
    if any(type(n) is not int for n in (treasury, reserve, on_call, z_loss, host_gain)):
        raise ValueError("integer desk and payoff parameters required")
    if treasury < 0 or min(reserve, on_call) <= 0 or host_gain < 0:
        raise ValueError("nonnegative treasury/gain and positive costs required")


def policy_rows(fast, late, *, authority, treasury, reserve, on_call, z_loss, host_gain):
    """Use fourths of a unit and a full cash test for each purchased mode."""
    accepted_parameters(treasury, reserve, on_call, z_loss, host_gain)
    if authority not in AUTHORITIES:
        raise ValueError("unknown authority")
    release = fast["routes4"][3] - late["routes4"][3]
    if not 0 <= release <= 4 or fast["routes4"][:3] != late["routes4"][:3]:
        raise ValueError("not a matched dispatch comparison")
    if fast["exits4"] - late["exits4"] != release or fast["y_score4"] != late["y_score4"]:
        raise ValueError("dispatch must not change Y's realized options")
    choices = {}
    base_origin = margin4(late, (41, 6, z_loss))
    for mode, required, cost4 in zip(MODES, (0, reserve, on_call), (0, 4*reserve, release*on_call)):
        timing = fast if mode != "late" else late
        additional = release if mode != "late" else 0
        origin_gross4 = margin4(timing, (41, 6, z_loss))
        host_gross4 = additional*host_gain
        origin_margin4 = origin_gross4 - (cost4 if authority == "origin" else 0)
        host_increment4 = host_gross4 - (cost4 if authority == "host" else 0)
        choices[mode] = {
            "cash_required": required,
            "affordable": required <= treasury,
            "cost4": cost4,
            "z_extra4": additional,
            "exits4": timing["exits4"],
            "routes4": timing["routes4"],
            "controller_delta4": origin_margin4 - base_origin if authority == "origin" else host_increment4,
            "origin_extraction_margin4": origin_margin4,
            "host_increment4": host_increment4,
        }
    best = max(v["controller_delta4"] for v in choices.values() if v["affordable"])
    return choices, tuple(m for m in MODES if choices[m]["affordable"] and choices[m]["controller_delta4"] == best)


def grid():
    for tickets in ticket_grid():
        fast, best_y = profiles(tickets, "protected", 0)
        late, late_best = profiles(tickets, "protected", 1)
        if best_y != late_best:
            raise ValueError("dispatch changes Y's best choices")
        for choice, treasury, reserve, loss, gain in product(best_y, (1, 2, 3), (1, 2), (5, -5), (1, 4)):
            case = dict(tickets=tickets, y_choice=choice, treasury=treasury,
                        reserve=reserve, on_call=3, z_loss=loss, host_gain=gain)
            arms = {a: policy_rows(fast[choice], late[choice], authority=a, treasury=treasury,
                                   reserve=reserve, on_call=3, z_loss=loss, host_gain=gain)
                    for a in AUTHORITIES}
            yield {**case, "release4": tickets[1] if choice == CHOICES[-1] else 0,
                   "y_score4": fast[choice]["y_score4"], "arms": arms}


def report(rows):
    counts = dict.fromkeys(("matched_best_pairs", "host_more_exits", "same_exits",
                            "origin_more_exits", "strict_deterrence_added_under_host",
                            "strict_deterrence_lost_under_host"), 0)
    for r in rows:
        a, b = (r["arms"][role] for role in AUTHORITIES)
        for ma, mb in product(a[1], b[1]):
            left, right = a[0][ma], b[0][mb]
            ax, bx = left["exits4"], right["exits4"]
            x, y = left["origin_extraction_margin4"], right["origin_extraction_margin4"]
            counts["matched_best_pairs"] += 1
            counts["host_more_exits" if bx > ax else "origin_more_exits" if ax > bx else "same_exits"] += 1
            counts["strict_deterrence_added_under_host"] += x > 0 > y
            counts["strict_deterrence_lost_under_host"] += x < 0 < y

    def witness(tickets, cash, reserve, loss, gain):
        r = next(r for r in rows if (r["tickets"], r["y_choice"], r["treasury"], r["reserve"],
                                     r["z_loss"], r["host_gain"]) ==
                 (tickets, "standby_b", cash, reserve, loss, gain))
        found = {"release_probability": str(Fraction(r["release4"], 4)),
                 "y_expected_utility": str(Fraction(r["y_score4"], 4))}
        for authority, (c, best) in r["arms"].items():
            found[authority] = {"best": best, "policies": {
                m: {"affordable": v["affordable"], **{k.removesuffix("4"): str(Fraction(v[k], 4))
                     for k in ("cost4", "z_extra4", "exits4", "controller_delta4", "origin_extraction_margin4")}}
                for m, v in c.items()}}
        return found

    return {"scope": "synthetic staffing choice conditional on extraction; no fitted parameters",
            "matched_cells_with_every_y_tie": len(rows),
            "full_grid_sha256": sha256((canonical(rows)+"\n").encode()).hexdigest(),
            "summary": counts, "witnesses": {
                "host_invests": witness((0,2,0,2),1,1,5,4),
                "origin_invests": witness((0,2,0,2),1,1,-5,1),
                "on_call_unfunded": witness((0,1,0,3),2,2,5,4),
                "on_call_funded": witness((0,1,0,3),3,2,5,4),
                "host_late_reserve_tie": witness((0,2,0,2),2,2,5,4),
            }}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="emit every policy and best reply")
    args = parser.parse_args()
    rows = list(grid())
    print(canonical(rows) if args.full else json.dumps(report(rows), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
