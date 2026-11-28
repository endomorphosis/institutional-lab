"""Bound pooled paired Brier loss on the fixed-margin ACS suppression support."""
from __future__ import annotations

from fractions import Fraction
import json

from validation.acs_bilateral_2024 import assay as bilateral


def transport_minimum(supply, demand, costs):
    """Exact integral minimum; verify full flow and no improving residual cycle."""
    mass = sum(supply.values())
    if (mass != sum(demand.values())
            or any(type(n) is not int or n < 0 for m in (supply, demand) for n in m.values())
            or any(i not in supply or j not in demand or type(c) is not int
                   for (i, j), c in costs.items())):
        raise ValueError("invalid residual transport inputs")
    origins = {i: k for k, i in enumerate(sorted(supply), 1)}
    destinations = {j: k for k, j in enumerate(sorted(demand), len(origins) + 1)}
    sink = len(origins) + len(destinations) + 1
    source, size = 0, sink + 1
    graph = [[] for _ in range(size)]

    def add(u, v, cap, cost):
        forward = [v, len(graph[v]), cap, cost]
        graph[u].append(forward)
        graph[v].append([u, len(graph[u]) - 1, 0, -cost])
        return forward

    for i, k in origins.items():
        add(source, k, supply[i], 0)
    for j, k in destinations.items():
        add(k, sink, demand[j], 0)
    tracked = {(i, j): add(origins[i], destinations[j], min(supply[i], demand[j]), c)
               for (i, j), c in sorted(costs.items())}
    remaining = mass
    while remaining:
        distance, prev = [None] * size, [None] * size
        distance[source] = 0
        for _ in range(size - 1):
            changed = False
            for u, edges in enumerate(graph):
                if distance[u] is None:
                    continue
                for idx, (v, _, cap, cost) in enumerate(edges):
                    candidate = distance[u] + cost
                    if cap and (distance[v] is None or candidate < distance[v]):
                        distance[v], prev[v] = candidate, (u, idx)
                        changed = True
            if not changed:
                break
        if distance[sink] is None:
            raise ValueError("suppression support cannot fill margins")
        path, v, delta = [], sink, remaining
        while v != source:
            if len(path) >= size or prev[v] is None:
                raise ArithmeticError("invalid shortest transport path")
            u, idx = prev[v]
            delta = min(delta, graph[u][idx][2])
            path.append((u, idx))
            v = u
        for u, idx in path:
            edge = graph[u][idx]
            edge[2] -= delta
            graph[edge[0]][edge[1]][2] += delta
        remaining -= delta

    rows, cols = dict.fromkeys(supply, 0), dict.fromkeys(demand, 0)
    objective = 0
    for (i, j), (v, reverse, _, cost) in tracked.items():
        n = graph[v][reverse][2]
        rows[i] += n
        cols[j] += n
        objective += n * cost
    if rows != supply or cols != demand:
        raise ArithmeticError("transport objective lacks a feasible witness")

    # Initializing all at zero tests for negative cycles in every component.
    distance = [0] * size
    for _ in range(size):
        changed = False
        for u, edges in enumerate(graph):
            for v, _, cap, cost in edges:
                if cap and distance[u] + cost < distance[v]:
                    distance[v] = distance[u] + cost
                    changed = True
        if not changed:
            return objective
    raise ArithmeticError("feasible transport is not certified optimal")


def off_diagonal(grid, outbound, inbound):
    states = set(outbound)
    if (not states or states != set(inbound)
            or set(grid) != {(i, j) for i in states for j in states}
            or any(grid[i, i] is not None for i in states)
            or any(type(n) is not int or n < 0 for d in (outbound, inbound) for n in d.values())
            or sum(outbound.values()) != sum(inbound.values())):
        raise ValueError("invalid endpoint frame")
    known, suppressed = {}, set()
    for (i, j), cell in grid.items():
        if i == j:
            continue
        if cell is None:
            suppressed.add((i, j))
        else:
            n = cell[0]
            if type(n) is not int or n < 0:
                raise ValueError("invalid displayed count")
            known[i, j] = n
    supply, demand = outbound.copy(), inbound.copy()
    for (i, j), n in known.items():
        supply[i] -= n
        demand[j] -= n
    if any(n < 0 for m in (supply, demand) for n in m.values()):
        raise ValueError("displayed counts exceed margins")
    return known, suppressed, supply, demand


def paired_bounds(grid, outbound, inbound, a, b, scale):
    """Lower and upper pooled Brier(A)-Brier(B), exact as Fractions."""
    known, suppressed, supply, demand = off_diagonal(grid, outbound, inbound)
    support = known.keys() | suppressed
    if type(scale) is not int or scale < 1 or sum(outbound.values()) < 1:
        raise ValueError("positive integer scale and positive national mass required")
    for p in (a, b):
        if (p.keys() != support or any(type(x) is not int or x < 0 for x in p.values())
                or any(sum(x for (i, _), x in p.items() if i == origin) != scale
                       for origin in outbound)):
            raise ValueError("forecast must be a full normalized off-diagonal frame")
    offset = sum(outbound[i] * (a[i, j] ** 2 - b[i, j] ** 2) for i, j in support)
    offset += 2 * scale * sum(n * (b[p] - a[p]) for p, n in known.items())
    costs = {p: b[p] - a[p] for p in suppressed}
    lo = transport_minimum(supply, demand, costs)
    hi = -transport_minimum(supply, demand, {p: -c for p, c in costs.items()})
    denominator = sum(outbound.values()) * scale ** 2
    return tuple(Fraction(offset + 2 * scale * v, denominator) for v in (lo, hi))


def coverage(margins, residual):
    if any(v <= 0 for v in margins.values()):
        raise ValueError("positive geography totals required for shares")
    shares = {s: Fraction(residual[s], n) for s, n in sorted(margins.items())}
    top = max(shares, key=shares.get)
    return {
        "equal_geography_mean": str(sum(shares.values()) / len(shares)),
        "geographies_above_one_percent": sum(x > Fraction(1, 100) for x in shares.values()),
        "geographies_above_two_percent": sum(x > Fraction(1, 50) for x in shares.values()),
        "largest": {"fips": top, "share": str(shares[top])},
        "by_fips": {s: str(x) for s, x in shares.items()},
    }


def forecasts(states):
    """Illustrative only: all rows uniform except opposed Wyoming tilts."""
    scale = 1000
    a = {(i, j): 20 for i in states for j in states if i != j}
    b = a.copy()
    a["56", "13"] += 20
    a["56", "18"] -= 20
    b["56", "13"] -= 20
    b["56", "18"] += 20
    return a, b, scale


def build_report():
    data = bilateral.load_normalized(bilateral.ROOT / "routes.csv")
    grid = bilateral.read_grid(data)
    margins, total = bilateral.published_margins()
    outbound, inbound = ({i: row[k] for i, row in margins.items()}
                         for k in ("outbound", "inbound"))
    _, _, supply, demand = off_diagonal(grid, outbound, inbound)
    a, b, scale = forecasts(outbound)
    lo, hi = paired_bounds(grid, outbound, inbound, a, b, scale)
    return {
        "schema": "institutional-lab/acs-bilateral-brier/v1",
        "normalized_source_sha256": bilateral.NORMALIZED_SHA256,
        "paired_margins_source_sha256": bilateral.SOURCE_SHA256,
        "national_suppression_share": str(Fraction(sum(supply.values()), total)),
        "outbound_coverage": coverage(outbound, supply),
        "inbound_coverage": coverage(inbound, demand),
        "illustrative_forecasts": {
            "base": "uniform 50 destinations per origin; opposed tilts on WY off-diagonals",
            "a_wy_tilt": {"13": 20, "18": -20},
            "b_wy_tilt": {"13": -20, "18": 20},
            "forecast_scale": scale,
            "pooled_brier_a_minus_b": [str(lo), str(hi)],
            "ranking_can_reverse": lo < 0 < hi,
        },
    }


if __name__ == "__main__":
    print(json.dumps(build_report(), sort_keys=True, separators=(",", ":")))
