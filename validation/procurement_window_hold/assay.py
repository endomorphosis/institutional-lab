"""Exact procurement review assay with separate deadlines and seat holds."""

from fractions import Fraction as F
from itertools import product
import json

from validation.procurement_exit.assay import GAIN, PENALTY, PROJECT_FLAG_RATES, settle


DESTINATIONS = ("B", "C")
SELECTIVE_CONFIRM = (F("1/5"), F("9/10"))


def trace(flag, confirm, slow, extend, hold, outside):
    """Allocate in order: early disclosure, outside arrivals, late disclosure."""
    if len(hold) != 2 or len(outside) != 2:
        raise ValueError("Specify a hold and outside arrival for each destination")
    if not flag and (confirm or slow):
        raise ValueError("No review without an initial finding")
    pending = flag and slow
    held = tuple(seat for seat, h in zip(DESTINATIONS, hold) if h and pending)
    early = settle(confirm and not slow, (1, 1))
    remaining = early["remaining_vacancies"].copy()
    outsiders, displaced = [], []
    for place, arrived in zip(DESTINATIONS, outside):
        if arrived and remaining[place]:
            if place in held:
                displaced.append(place)
            else:
                outsiders.append(place)
                remaining[place] = 0
    late = settle(confirm and slow and extend, tuple(remaining[p] for p in DESTINATIONS))
    final = late["remaining_vacancies"]
    origin_moves = early["moves"] + late["moves"]
    shifted = {place: early["destination_receipts"][place] + late["destination_receipts"][place]
               for place in DESTINATIONS}
    return {
        "pending_at_deadline": pending, "held": held, "outside_admitted": outsiders,
        "outside_blocked_by_hold": displaced, "early_moves": early["moves"], "late_moves": late["moves"],
        "late_applicants": late["applicants"], "unused_held": [p for p in held if final[p]],
        "vacant_at_end": final, "origin_moves": origin_moves, "a_receipts_shifted_by_place": shifted,
        "a_receipts_remaining": early["source_receipts"] - sum(late["destination_receipts"].values()),
        "fine": PENALTY if confirm else 0,
    }


def evaluate(flag, confirm, fast, fragmented, extend, hold, outside):
    flag, confirm, fast = map(F, (flag, confirm, fast))
    if not all(0 <= p <= 1 for p in (flag, confirm, fast)):
        raise ValueError("Expected probabilities within [0,1]")
    events = [(1 - flag, trace(False, False, False, extend, hold, outside))]
    # A hold decision sees that review is pending, not its eventual resolution.
    for yes, slow in product((False, True), repeat=2):
        prob = flag * (confirm if yes else 1 - confirm) * (1 - fast if slow else fast)
        events.append((prob, trace(True, yes, slow, extend, hold, outside)))

    def expected(fn):
        return sum(prob * fn(path) for prob, path in events)

    fine = expected(lambda p: p["fine"])
    source_loss = expected(lambda p: sum(p["a_receipts_shifted_by_place"].values()))
    return {
        "events": [{"mass": prob, "trace": path} for prob, path in events],
        "expected_fine": fine, "expected_a_receipts_lost": source_loss,
        "expected_payoff": fragmented * GAIN - fine - source_loss,
        "expected_a_moves": expected(lambda p: len(p["origin_moves"])),
        "expected_outside_moves": expected(lambda p: len(p["outside_admitted"])),
        "expected_outside_blocked_by_hold": expected(lambda p: len(p["outside_blocked_by_hold"])),
        "expected_unused_held": expected(lambda p: len(p["unused_held"])),
    }


def contrast(extend, hold, outside, fast=F("3/4"), confirm=SELECTIVE_CONFIRM, rates=PROJECT_FLAG_RATES):
    lawful, split = (
        evaluate(p, a, fast, i == 1, extend, hold, outside)
        for i, (p, a) in enumerate(zip(rates, confirm, strict=True))
    )
    advantage = split["expected_payoff"] - lawful["expected_payoff"]
    return {"lawful": lawful, "fragmented": split, "split_advantage": advantage,
            "choice": "lawful" if advantage < 0 else "split" if advantage > 0 else "tie"}


def report():
    policies = {
        "baseline": (False, (False, False)),
        "extend_only": (True, (False, False)),
        "hold_B_only": (False, (True, False)),
        "extend_and_hold_B": (True, (True, False)),
        "extend_and_hold_both": (True, (True, True)),
    }
    demand = {"both_arrive": (True, True), "only_B_arrives": (True, False), "quiet": (False, False)}
    rows = []
    for (policy, (extend, hold)), (market, outside) in product(policies.items(), demand.items()):
        result = contrast(extend, hold, outside)
        stats = ("expected_fine", "expected_a_receipts_lost", "expected_a_moves",
                 "expected_outside_moves", "expected_outside_blocked_by_hold", "expected_unused_held")
        rows.append({"policy": policy, "market": market,
                     **{k: result[k] for k in ("choice", "split_advantage")},
                     **{a: {k: result[a][k] for k in stats} for a in ("lawful", "fragmented")}})
    return {"scope": "synthetic window and physical capacity; no field effect or welfare estimate",
            "initial_rates": PROJECT_FLAG_RATES, "confirm_given_flag": SELECTIVE_CONFIRM,
            "early_given_flag": F("3/4"), "cases": rows,
            "slow_confirmed_one_hold": trace(True, True, True, True, (True, False), (True, True)),
            "slow_reversed_one_hold": trace(True, False, True, True, (True, False), (True, True))}


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
