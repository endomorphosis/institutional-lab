"""Compose the matched agenda trace with one deterministic service queue."""

from collections import Counter
from dataclasses import asdict, dataclass
from itertools import combinations, product
import json

from validation.matched_agenda_override.assay import Arm, World, replay as agenda_replay

REGION = ("A", "B", "C")
DAYS = (3, 5, 6)
RULES = ("standing", "earliest_deadline")
ORDERS = ("ABC", "BAC")


@dataclass(frozen=True)
class Case:
    yes: int
    operating_ready: bool
    a_deadline: int
    b_deadline: int
    slots_day3: int
    rule: str
    standing_order: str

    def __post_init__(self):
        World(self.yes, self.operating_ready, self.a_deadline)
        if (self.a_deadline not in (4, 5, 6) or
                type(self.b_deadline) is not int or self.b_deadline not in (4, 5) or
                type(self.slots_day3) is not int or self.slots_day3 not in (1, 2) or
                self.rule not in RULES or self.standing_order not in ORDERS):
            raise ValueError("case is outside the declared service assay domain")


def assignment_envelope(eligibility, deadlines, slots):
    """Count all feasible assignments of residents to dates (not slot IDs)."""
    options = [
        [None] + [day for day in slots if eligibility[name] is not None
                  and eligibility[name] <= day <= deadlines[name]]
        for name in REGION
    ]
    achievable = [0] * (len(REGION) + 1)
    for assignment in product(*options):
        occupied = Counter(date for date in assignment if date is not None)
        if all(count <= slots[date] for date, count in occupied.items()):
            achievable[sum(occupied.values())] += 1
    top = max(i for i, count in enumerate(achievable) if count)
    return {
        "possible_total": top,
        "max_attainments": achievable[top],
        "feasible_assignments": sum(achievable),
    }


def replay(arm, case):
    old = asdict(agenda_replay(arm, World(case.yes, case.operating_ready, case.a_deadline)))
    eligibility = dict(zip(REGION, (old.pop("service_day"), 3, 5)))
    deadlines = dict(zip(REGION, (case.a_deadline, case.b_deadline, 6)))
    slots = dict(zip(DAYS, (case.slots_day3, 1, 1)))
    appointed = dict.fromkeys(REGION)
    ledger = []
    for day, capacity in slots.items():
        rank = case.standing_order.index
        waiting = [
            name for name in REGION if appointed[name] is None
            and eligibility[name] is not None and eligibility[name] <= day <= deadlines[name]
        ]
        if case.rule == "earliest_deadline":
            waiting.sort(key=lambda name: (deadlines[name], rank(name)))
        else:
            waiting.sort(key=rank)
        winners = waiting[:capacity]
        for name in winners:
            appointed[name] = day
        ledger.append({"day": day, "capacity": capacity, "queue": waiting,
                       "served": winners, "unused_slots": capacity - len(winners)})
    return {
        "arm": arm.value, "agenda_trace": old, "eligibility": eligibility,
        "deadlines": deadlines, "appointments": appointed, "queue_trace": ledger,
        "a_completed": int(appointed["A"] is not None),
        "other_completed": sum(appointed[name] is not None for name in ("B", "C")),
        "actual_total": sum(date is not None for date in appointed.values()),
        **assignment_envelope(eligibility, deadlines, slots),
    }


def sign_name(change):
    return "positive" if change > 0 else "negative" if change < 0 else "zero"


def report():
    worlds, comparisons, joint = [], {}, Counter()
    keys = ("a_completed", "other_completed", "actual_total", "possible_total", "a_earlier")
    for args in product((2, 3), (False, True), (4, 5, 6), (4, 5), (1, 2), RULES, ORDERS):
        case = Case(*args)
        rows = [replay(arm, case) for arm in Arm]
        worlds.append({"inputs": asdict(case), "arms": rows})
        for left, right in combinations(rows, 2):
            pair = left["arm"] + " minus " + right["arm"]
            counts = comparisons.setdefault(pair, {
                key: dict.fromkeys(("positive", "zero", "negative"), 0) for key in keys
            })
            signs = {key: sign_name(left[key] - right[key]) for key in keys[:-1]}
            # Prefer any actual service over no service, and earlier over later.
            signs["a_earlier"] = sign_name(
                (right["appointments"]["A"] or DAYS[-1] + 1) -
                (left["appointments"]["A"] or DAYS[-1] + 1))
            for key, sign in signs.items():
                counts[key][sign] += 1
            if left["arm"] == Arm.CENTRAL.value and right["arm"] == Arm.EXECUTABLE.value:
                joint["/".join(signs[key] for key in ("a_earlier", "actual_total"))] += 1
    return {
        "scope": "synthetic held-world, three-resident, shared dated service slots",
        "worlds": len(worlds), "cells": len(worlds) * len(Arm),
        "comparisons": comparisons,
        "central_vs_executable_a_earlier_then_actual_total": dict(joint),
        "rows": worlds,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
