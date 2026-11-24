"""Fixed, one-phase admission with nested minimum dwelling requirements.

Counts refer to households and indivisible dwellings, not people or beds.
"""
from collections.abc import Iterable, Sequence
import json


def _counts(values: Sequence[int]) -> tuple[int, ...]:
    result = tuple(values)
    if not result or any(type(n) is not int or n < 0 for n in result):
        raise ValueError("expected nonempty nonnegative integer tier counts")
    return result


def capacity_audit(demand: Sequence[int], stock: Sequence[int]) -> dict:
    """Return a sharp bound plus a matching witness, in ascending tier order."""
    demand, stock = _counts(demand), _counts(stock)
    if len(demand) != len(stock):
        raise ValueError("demand and stock must use the same tiers")
    width = len(demand)
    need = available = excess = 0
    cuts = [None] * width
    for tier in range(width - 1, -1, -1):
        need += demand[tier]
        available += stock[tier]
        excess = max(excess, need - available)
        cuts[tier] = {
            "minimum_tier": tier,
            "households": need,
            "compatible_units": available,
            "shortfall": max(0, need - available),
        }

    # A nested cut witness: protect the most constrained households first,
    # using the smallest fitting remaining stock block.
    remaining = list(stock)
    matches: list[tuple[int, int, int]] = []
    for required in range(width - 1, -1, -1):
        unmatched = demand[required]
        for tier in range(required, width):
            if not unmatched:
                break
            admitted = min(unmatched, remaining[tier])
            if admitted:
                matches.append((required, tier, admitted))
                unmatched -= admitted
                remaining[tier] -= admitted

    maximum = sum(demand) - excess
    if sum(n for _, _, n in matches) != maximum:
        raise AssertionError("matching does not attain the nested cut bound")
    pooled = min(sum(demand), sum(stock))
    return {
        "demand": demand,
        "stock": stock,
        "maximum_households": maximum,
        "pooled_ceiling": pooled,
        "pooling_overstatement": pooled - maximum,
        "cuts": cuts,
        "matching": matches,
        "unused_by_tier": remaining,
    }


def first_fit(queue: Iterable[int], stock: Sequence[int], *, largest: bool = False) -> list[int | None]:
    """Fixed arrival order; accept at most one compatible unit per household."""
    remaining = list(_counts(stock))
    assignments = []
    for required in queue:
        if type(required) is not int or not 0 <= required < len(remaining):
            raise ValueError("unknown requirement tier")
        tiers = range(required, len(remaining))
        assigned = next(
            (tier for tier in (reversed(tiers) if largest else tiers) if remaining[tier]), None
        )
        if assigned is not None:
            remaining[assigned] -= 1
        assignments.append(assigned)
    return assignments


def assay() -> dict:
    demand = (6, 6, 12)
    stocks = {
        "A_high_total_low_large_stock": (12, 8, 4),
        "B_low_total_high_large_stock": (3, 5, 12),
        "C_same_total_reprofiled": (4, 8, 12),
    }
    queue = (0,) * demand[0] + (1,) * demand[1] + (2,) * demand[2]
    return {
        "evidence": "synthetic integer stress test; no empirical calibration",
        "metric": "one-phase completed household admissions, without weighting or utility",
        "tiers": ["small", "medium", "large"],
        "fixed_queue": queue,
        "destinations": {
            name: dict(capacity_audit(demand, stock),
                       fifo_largest_fit=first_fit(queue, stock, largest=True),
                       fifo_smallest_fit=first_fit(queue, stock))
            for name, stock in stocks.items()
        },
    }


if __name__ == "__main__":
    print(json.dumps(assay(), indent=2, sort_keys=True))
