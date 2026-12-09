"""Exact synthetic assay: eligibility, authorization, passage, and delivery."""
from dataclasses import asdict, dataclass
from enum import Enum
from itertools import product
import json


class Arm(str, Enum):
    CENTRAL = "central_schedules"
    EXECUTABLE = "veto_executable_bypass"
    NOMINAL = "veto_nominal_bypass"


@dataclass(frozen=True)
class World:
    yes: int
    operating_ready: bool
    deadline: int

    def __post_init__(self):
        if type(self.yes) is not int or not 0 <= self.yes <= 5:
            raise ValueError("yes must be an integer count from zero to five")
        if type(self.operating_ready) is not bool:
            raise ValueError("operating_ready must be boolean")
        if type(self.deadline) is not int or self.deadline < 0:
            raise ValueError("deadline must be a nonnegative integer")


@dataclass(frozen=True)
class Trace:
    filed_day: int | None
    qualified_day: int | None
    agenda_day: int | None
    vote_day: int | None
    passage_day: int | None
    service_day: int | None


def replay(arm: Arm, world: World) -> Trace:
    """Full potential trace, without observation-horizon truncation."""
    if not isinstance(arm, Arm):
        raise ValueError("unknown agenda arm")
    majority = world.yes >= 3
    if arm is Arm.CENTRAL:
        filed = qualified = None
        agenda = 1
    else:
        filed = 1
        qualified = filed if majority else None
        agenda = 3 if qualified is not None and arm is Arm.EXECUTABLE else None

    vote = None if agenda is None else agenda + 1
    passage = vote if majority else None
    service = passage + 1 if passage is not None and world.operating_ready else None
    return Trace(filed, qualified, agenda, vote, passage, service)


def cutoff(day, deadline, *, inclusive):
    if day is None:
        return False
    return day <= deadline if inclusive else day < deadline


def report():
    rows = []
    summary = {}
    endpoints = ("qualification", "agenda", "vote", "passage", "service")
    for arm in Arm:
        counts = {f"{name}_{rule}": 0 for name in endpoints
                  for rule in ("by_deadline", "before_deadline")}
        for deadline, yes, ready in product((1, 3, 4, 5), (0, 2, 3, 5), (False, True)):
            world = World(yes, ready, deadline)
            trace = replay(arm, world)
            days = (trace.qualified_day, trace.agenda_day, trace.vote_day,
                    trace.passage_day, trace.service_day)
            observed = {}
            for name, day in zip(endpoints, days):
                for rule, inclusive in (("by_deadline", True), ("before_deadline", False)):
                    key = f"{name}_{rule}"
                    observed[key] = cutoff(day, deadline, inclusive=inclusive)
                    counts[key] += observed[key]
            rows.append({"arm": arm.value, **asdict(world), **asdict(trace), **observed})
        summary[arm.value] = counts
    return {"scope": "synthetic held-world stage accounting",
            "worlds": len(rows) // len(Arm), "cells": len(rows),
            "summary": summary, "rows": rows}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
