"""Exact static exit matching under strict bilateral preference, not a world run."""
import json
from itertools import product

from .joint_exit_allocation import analyze, verify


def evaluate(residents, capacities, priorities, gain):
    """Enumerate feasible and pairwise-stable assignments (at most 5**6)."""
    if (not isinstance(residents, (list, tuple)) or len(residents) > 6
            or not isinstance(capacities, dict) or not 1 <= len(capacities) <= 4):
        raise ValueError("Expected at most six residents and one to four destinations")
    if type(gain) is not int or abs(gain) > 10**9:
        raise ValueError("Gain must be a bounded integer")
    # Reuse the existing eligibility/ID/capacity input contract, but keep orders.
    frontier = analyze(residents, capacities)
    if not verify(residents, capacities, frontier):
        raise ArithmeticError("Unverified feasibility frontier")
    if not isinstance(priorities, dict) or priorities.keys() != capacities.keys():
        raise ValueError("Each destination must have a priority list")
    orders = {r["id"]: tuple(r["destinations"]) for r in residents}
    losses = {r["id"]: r["loss"] for r in residents}
    ids = sorted(orders)
    slots = sorted(capacities)
    ranks = {}
    for d in slots:
        listing = priorities[d]
        expected = {i for i in ids if d in orders[i]}
        if (not isinstance(listing, (list, tuple))
                or len(listing) != len(expected)
                or any(type(i) is not str for i in listing)
                or set(listing) != expected):
            raise ValueError("Priorities must rank exactly all eligible residents, once each")
        ranks[d] = {i: rank for rank, i in enumerate(listing)}

    stable = []
    feasible = 0
    minimum = frontier["frontier"][-1]["minimum"]["loss"]
    maximum = frontier["frontier"][-1]["maximum"]["loss"]
    cardinality = frontier["maximum_exit_count"]
    for choices in product(*(orders[i] + (None,) for i in ids)):
        occupants = {d: [] for d in slots}
        for i, d in zip(ids, choices):
            if d is not None:
                occupants[d].append(i)
        if any(len(occupants[d]) > capacities[d] for d in slots):
            continue
        feasible += 1
        for i, choice in zip(ids, choices):
            preferred = orders[i] if choice is None else orders[i][:orders[i].index(choice)]
            if any(len(occupants[d]) < capacities[d]
                   or any(ranks[d][i] < ranks[d][j] for j in occupants[d]) for d in preferred):
                break  # A willing resident and an accepting destination can block.
        else:
            assignment = {i: d for i, d in zip(ids, choices) if d is not None}
            loss = sum(losses[i] for i in assignment)
            row = frontier["frontier"][len(assignment)]
            if not row["minimum"]["loss"] <= loss <= row["maximum"]["loss"]:
                raise ArithmeticError("Stable assignment outside certified frontier")
            stable.append(dict(assignment=assignment, count=len(assignment),
                               owner_loss=loss, extraction_advantage=gain-loss))
    if not stable:
        raise ArithmeticError("Strict responsive priorities should admit a stable matching")
    return dict(residents=[dict(id=i, loss=losses[i], destinations=list(orders[i])) for i in ids],
                capacities=dict(sorted(capacities.items())),
                priorities={d: list(priorities[d]) for d in slots},
                gain=gain, feasible_assignments=feasible,
                maximum_feasible_count=cardinality, maximum_feasible_loss_range=[minimum, maximum],
                stable_assignments=stable)


def report():
    rows = [dict(id="flexible", loss=4, destinations=["A", "B"]),
            dict(id="restricted", loss=7, destinations=["A"])]
    crossed = [rows[0], dict(id="restricted", loss=7, destinations=["B", "A"])]
    fixtures = [
        ("flexible_first_at_A", rows, {"A": ["flexible", "restricted"], "B": ["flexible"]}),
        ("restricted_first_at_A", rows, {"A": ["restricted", "flexible"], "B": ["flexible"]}),
        ("different_routes_both_stable", crossed,
         {"A": ["restricted", "flexible"], "B": ["flexible", "restricted"]}),
    ]
    return dict(schema="institutional-lab/stable-exit-admission/v1",
                scope="Constructed static eligibility, preferences, capacity and signed losses. "
                      "Pairwise stability is not empirical validation, welfare, or a world run.",
                cases=[dict(case=name, **evaluate(residents, {"A": 1, "B": 1}, priorities, 10))
                       for name, residents, priorities in fixtures])


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
