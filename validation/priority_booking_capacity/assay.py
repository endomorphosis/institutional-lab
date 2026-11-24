"""Exact capacity game with priority claims on the two new slots."""
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import product
import json

from validation.score_exit_capacity.assay import choice
from validation.strategic_receiving_capacity.assay import PROFILES


@dataclass(frozen=True)
class Cell:
    policy: str
    origin_arrivals: tuple[int, int]
    priority_arrivals: tuple[int, int]
    destination_net: tuple[int, int]


def resolve(build, claims, arrival_value=(5, 5), cost=(2, 2)):
    """Honor route-specific claims before A's best response; no spillovers."""
    if build not in PROFILES or claims not in PROFILES:
        raise ValueError("expected binary build and claim profiles")
    b, c = build
    booked = tuple(i * j for i, j in zip(build, claims, strict=True))
    response, options = choice(4, (2 + b - booked[0], c - booked[1]), True)
    row = options[response]
    origin = (row.arrivals[0] - 2, row.arrivals[1])
    net = tuple((o + e) * r - i * k for o, e, r, i, k in zip(
        origin, booked, arrival_value, build, cost, strict=True))
    return Cell(response, row.arrivals, booked, net)


def law(p_b: Q, p_c: Q, overlap: Q) -> tuple[Q, ...]:
    """Probabilities for priority claim pairs in 00, 01, 10, 11 order."""
    values = (p_b, p_c, overlap)
    if any(isinstance(v, bool) or not isinstance(v, (int, Q)) for v in values):
        raise TypeError("claim probabilities must be exact")
    p_b, p_c, overlap = map(Q, values)
    probabilities = (1 - p_b - p_c + overlap, p_c - overlap, p_b - overlap, overlap)
    if min(probabilities) < 0:
        raise ValueError("inconsistent joint claim probabilities")
    return probabilities


def summarize(p_b, p_c, overlap, arrival_value=(5, 5), cost=(2, 2)):
    if len(arrival_value) != 2 or len(cost) != 2 or any(
        type(v) is not int or v < 0 for v in (*arrival_value, *cost)
    ):
        raise ValueError("two nonnegative integer receiving values and costs required")
    probabilities = law(p_b, p_c, overlap)
    results = {}
    for x in PROFILES:
        cells = [resolve(x, claims, arrival_value, cost) for claims in PROFILES]
        nets = tuple(sum(p * v.destination_net[i] for p, v in zip(probabilities, cells, strict=True))
                     for i in (0, 1))
        service = sum(p for p, v in zip(probabilities, cells, strict=True) if v.policy == "service")
        results[x] = (nets, Q(service))
    pure = [x for x, (u, _) in results.items()
            if u[0] >= results[1 - x[0], x[1]][0][0]
            and u[1] >= results[x[0], 1 - x[1]][0][1]]
    return {
        "joint_claim_probabilities": probabilities,
        "any_claim": 1 - probabilities[0],
        "profiles": [[x, u, s] for x, (u, s) in results.items()],
        "pure_equilibria": pure,
    }


def report():
    p = Q(3, 10)
    return {
        "schema": "institutional-lab/priority-booking-capacity/v1",
        "arrival_value": [5, 5],
        "slot_cost": [2, 2],
        "marginal_claim_probabilities": [p, p],
        "profile_columns": ["build_b_c", "expected_net_b_c", "probability_origin_service"],
        "cases": {
            "coincident": summarize(p, p, p),
            "independent": summarize(p, p, p * p),
            "disjoint": summarize(p, p, 0),
            "weak_threshold": summarize(p, p, Q(1, 5)),
        },
        "full_build_state_columns": ["claims", "origin_policy", "origin_arrivals", "priority_arrivals", "net"],
        "full_build_states": [[x, v.policy, v.origin_arrivals, v.priority_arrivals, v.destination_net]
                              for x in PROFILES if (v := resolve((1, 1), x))],
    }


def render(result):
    return json.dumps(result, sort_keys=True, separators=(",", ":"), default=str) + "\n"


if __name__ == "__main__":
    print(render(report()), end="")
