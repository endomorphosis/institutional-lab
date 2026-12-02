"""Value each stable exit routing with signed receiving-jurisdiction receipts."""

from fractions import Fraction as Q
import json

from .stable_exit_admission import evaluate as stable_exit


def evaluate(residents, capacities, priorities, gain, shares, receipts):
    """Hold matching fixed conditional on preferences, and value origin owner separately."""
    panel = stable_exit(residents, capacities, priorities, gain)
    if not isinstance(shares, dict) or shares.keys() != capacities.keys():
        raise ValueError("Specify exactly one owner share per destination")
    shares = shares.copy()
    for d, value in shares.items():
        if isinstance(value, bool) or not isinstance(value, (int, Q)):
            raise TypeError("Owner shares must be exact rationals")
        if not 0 <= value <= 1:
            raise ValueError("Owner shares must be in [0,1]")
        shares[d] = Q(value)
    expected = {r["id"]: set(r["destinations"]) for r in panel["residents"]}
    if not isinstance(receipts, dict) or receipts.keys() != expected.keys():
        raise ValueError("Specify one receiving-receipt row per resident")
    for i, row in receipts.items():
        if not isinstance(row, dict) or row.keys() != expected[i]:
            raise ValueError("Specify receiving receipts for all and only eligible routes")
        if any(type(x) is not int or abs(x) > 10**9 for x in row.values()):
            raise ValueError("Receiving receipts must be bounded signed integers")

    values = []
    for item in panel["stable_assignments"]:
        assigned = item["assignment"]
        by_destination = {
            d: sum(receipts[i][d] for i in assigned if assigned[i] == d)
            for d in sorted(capacities)
        }
        origin_owner = {d: shares[d] * v for d, v in by_destination.items()}
        other_owners = {d: v - origin_owner[d] for d, v in by_destination.items()}
        cross = sum(origin_owner.values(), Q(0))
        values.append({
            "assignment": assigned, "departing_ids": sorted(assigned),
            "origin_loss": item["owner_loss"],
            "origin_only_extraction_advantage": item["extraction_advantage"],
            "destination_receipts": by_destination,
            "destination_receipts_origin_owner": origin_owner,
            "destination_receipts_other_owners": other_owners,
            "cross_receipt_share_value": cross,
            "portfolio_extraction_advantage": item["extraction_advantage"] + cross,
        })
    margins = [r["portfolio_extraction_advantage"] for r in values]
    return {
        "residents": panel["residents"], "capacities": panel["capacities"],
        "priorities": panel["priorities"], "gain_before_exit": gain,
        "owner_destination_shares": shares, "receipts_by_eligible_route": receipts,
        "maximum_feasible_count": panel["maximum_feasible_count"],
        "stable_routings": values,
        "stable_margin_range": [min(margins), max(margins)],
        "has_opposite_strict_signs": min(margins) < 0 < max(margins),
    }


def _serialize(value):
    if isinstance(value, dict):
        return {key: _serialize(v) for key, v in value.items()}
    if isinstance(value, list):
        return [_serialize(v) for v in value]
    return str(value) if isinstance(value, Q) else value


def report():
    residents = [
        {"id": "flexible", "loss": 4, "destinations": ["A", "B"]},
        {"id": "restricted", "loss": 7, "destinations": ["B", "A"]},
    ]
    capacity = {"A": 1, "B": 1}
    priorities = {"A": ["restricted", "flexible"], "B": ["flexible", "restricted"]}
    cases = {}
    for name, share_a, receipt_ra in (
            ("no_cross_ownership", 0, 4), ("exact_tie_on_one_route", Q(1, 4), 4),
            ("opposite_strict_choices", Q(1, 2), 4), ("costly_arrival", Q(1, 2), -4)):
        cases[name] = evaluate(
            residents, capacity, priorities, 10, {"A": share_a, "B": 0},
            {"flexible": {"A": 0, "B": 0}, "restricted": {"A": receipt_ra, "B": 0}},
        )
    return _serialize({
        "schema": "institutional-lab/stable-exit-portfolio/v1",
        "scope": "Synthetic two stable continuations, no probability or equilibrium selection.",
        "cases": cases,
    })


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
