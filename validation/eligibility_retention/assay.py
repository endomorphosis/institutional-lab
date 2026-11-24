"""Exact two-period eligibility × starting-roster experiment."""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
import json

ACTIONS = ("idle", "service", "display")  # earlier action wins exact ties
# Cutoffs on the common uniform grid {0, ..., 7}, using strict comparisons.
SIGNALS = {"service_aligned": (2, 6, 2), "gameable": (2, 6, 7)}
ROSTERS = {"unselected": ("capable", "costly", "costly", "costly"),
           "screened": ("capable", "capable", "capable", "costly")}
COSTS = {"capable": (0, 1, Q(3, 2)), "costly": (0, 4, Q(3, 2))}
CURRENT = (0, 4, -1)
# Next-period public value above a common replacement's value.
CONTINUITY = {"capable": 2, "costly": -2}
METRICS = ("service", "display", "retained", "current_welfare",
           "continuity_welfare", "total_welfare")


@dataclass(frozen=True)
class Outcome:
    action: int
    score_passed: bool
    retained: bool
    current_welfare: int
    continuity_welfare: int

    def metrics(self) -> tuple[int, ...]:
        return (int(self.action == 1), int(self.action == 2), int(self.retained),
                self.current_welfare, self.continuity_welfare,
                self.current_welfare + self.continuity_welfare)


def choose(kind: str, signal: str, eligible: bool, rent: int | Q) -> int:
    """Choose before seeing the score draw. A denied continuation pays zero rent."""
    if isinstance(rent, bool) or not isinstance(rent, (int, Q)) or rent < 0:
        raise ValueError("rent must be an exact nonnegative integer or Fraction")
    if type(eligible) is not bool:
        raise TypeError("eligibility must be boolean")
    c, k = COSTS[kind], SIGNALS[signal]
    return max(range(len(ACTIONS)), key=lambda a: (Q(k[a], 8) * rent if eligible else 0) - c[a])


def replay(kind: str, signal: str, eligible: bool, rent: int | Q, draw: int) -> Outcome:
    if type(draw) is not int or draw not in range(8):
        raise ValueError("score draw must be an integer in [0, 7]")
    a = choose(kind, signal, eligible, rent)
    passed = draw < SIGNALS[signal][a]
    retained = eligible and passed
    return Outcome(a, passed, retained, CURRENT[a], CONTINUITY[kind] if retained else 0)


def mean_for_roster(roster: str, signal: str, eligible: bool, rent: int | Q) -> dict[str, Q]:
    rows = [replay(kind, signal, eligible, rent, draw).metrics()
            for kind, draw in product(ROSTERS[roster], range(8))]
    return {name: Q(sum(values), len(rows)) for name, values in zip(METRICS, zip(*rows), strict=True)}


def difference(left: dict[str, Q], right: dict[str, Q]) -> dict[str, Q]:
    return {k: left[k] - right[k] for k in METRICS}


def report() -> dict:
    by_signal = {}
    for signal in SIGNALS:
        run = {(r, e): mean_for_roster(r, signal, e, rent=6)
               for r, e in product(ROSTERS, (False, True))}
        eligible_effect = {r: difference(run[r, True], run[r, False]) for r in ROSTERS}
        by_signal[signal] = {
            "cells": {r: {"ineligible": run[r, False], "eligible": run[r, True]} for r in ROSTERS},
            "eligibility_effect": eligible_effect,
            "roster_effect": {key: difference(run["screened", e], run["unselected", e])
                              for e, key in ((False, "ineligible"), (True, "eligible"))},
            "interaction": difference(eligible_effect["screened"], eligible_effect["unselected"]),
        }
    return {
        "schema": "institutional-lab/eligibility-retention/v1",
        "scope": "synthetic exact expectation across common score draws, not an empirical estimate",
        "rent": 6,
        "actions": ACTIONS,
        "cutoff_out_of": 8,
        "score_cutoffs": SIGNALS,
        "rosters": ROSTERS,
        "private_costs": COSTS,
        "current_welfare": CURRENT,
        "continuity_welfare_relative_to_replacement": CONTINUITY,
        "results": by_signal,
        "gameable_capable_rent_sweep": {str(r): ACTIONS[choose("capable", "gameable", True, r)]
                                        for r in range(7)},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
