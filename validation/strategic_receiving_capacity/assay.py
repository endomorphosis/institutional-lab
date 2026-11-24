"""Two receiving jurisdictions choose whether to install one extra slot."""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
import json

from validation.score_exit_capacity.assay import choice

PROFILES = tuple(product((0, 1), repeat=2))


@dataclass(frozen=True)
class Outcome:
    policy: str
    arrivals: tuple[int, int]
    net_destination: tuple[int, int]
    resident_value: int
    joint_value: int


def board(surplus: tuple[int, int], cost: tuple[int, int]) -> dict[tuple[int, int], Outcome]:
    """Compute the origin's response before evaluating either receiver."""
    if len(surplus) != 2 or len(cost) != 2 or any(
        type(v) is not int or v < 0 for v in (*surplus, *cost)
    ):
        raise ValueError("expected nonnegative integer arrival surplus and slot cost for B and C")
    rows = {}
    for b, c in PROFILES:
        policy, options = choice(4, (2 + b, c), True)
        row = options[policy]
        new_b, new_c = row.arrivals[0] - 2, row.arrivals[1]
        values = (new_b * surplus[0] - b * cost[0], new_c * surplus[1] - c * cost[1])
        rows[b, c] = Outcome(policy, row.arrivals, values, row.resident_value,
                             row.resident_value + sum(values))
    return rows


def pure_equilibria(rows: dict[tuple[int, int], Outcome]) -> list[tuple[int, int]]:
    return [
        (b, c) for b, c in PROFILES
        if rows[b, c].net_destination[0] >= rows[1 - b, c].net_destination[0]
        and rows[b, c].net_destination[1] >= rows[b, 1 - c].net_destination[1]
    ]


def interior_equilibrium(rows: dict[tuple[int, int], Outcome]) -> tuple[Q, Q] | None:
    """Unique full-support equilibrium when both indifference equations have unique interior roots.

    Degenerate equilibrium continua with ties are outside this diagnostic.
    """
    def opponent_mix(adv_if_absent, adv_if_present):
        slope = adv_if_absent - adv_if_present
        if not slope:
            return None
        p = Q(adv_if_absent, slope)
        return p if 0 < p < 1 else None

    def delta(i, b, c):
        return rows[b, c].net_destination[i]

    p_c = opponent_mix(delta(0, 1, 0) - delta(0, 0, 0), delta(0, 1, 1) - delta(0, 0, 1))
    p_b = opponent_mix(delta(1, 0, 1) - delta(1, 0, 0), delta(1, 1, 1) - delta(1, 1, 0))
    return (p_b, p_c) if p_b is not None and p_c is not None else None


def expected_joint(rows, p_b: Q, p_c: Q) -> Q:
    return sum((p_b if b else 1 - p_b) * (p_c if c else 1 - p_c) * v.joint_value
               for (b, c), v in rows.items())


def summarize(surplus, cost):
    rows = board(surplus, cost)
    pure = pure_equilibria(rows)
    mix = interior_equilibrium(rows)
    optimum = max(v.joint_value for v in rows.values())
    return {
        "arrival_surplus": surplus,
        "slot_cost": cost,
        "cells": [[list(p), v.policy, list(v.arrivals), list(v.net_destination),
                   v.resident_value, v.joint_value] for p, v in rows.items()],
        "pure_equilibria": pure,
        "joint_value_maximizers": [p for p, v in rows.items() if v.joint_value == optimum],
        "equilibrium_joint_value_gaps": [optimum - rows[p].joint_value for p in pure],
        "interior_mix": None if mix is None else {
            "invest_b_c": mix,
            "probability_of_service": mix[0] * mix[1],
            "expected_joint_value": expected_joint(rows, *mix),
        },
    }


def report():
    return {
        "schema": "institutional-lab/strategic-receiving-capacity/v1",
        "cell_columns": ["build_b_c", "origin_policy", "arrivals_b_c", "net_destination_b_c",
                         "origin_resident_value", "joint_value"],
        "cases": {
            "moderate_arrival_surplus": summarize((5, 5), (1, 1)),
            "high_arrival_surplus": summarize((30, 30), (1, 1)),
            "no_arrival_surplus": summarize((0, 0), (1, 1)),
            "asymmetric_arrival_surplus": summarize((1, 5), (2, 1)),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, separators=(",", ":"), default=str))
