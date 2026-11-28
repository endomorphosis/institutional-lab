"""Construct exact fixed-margin witnesses, not estimates of bilateral flows."""
from __future__ import annotations

from collections import deque
from hashlib import sha256
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "acs_origin_destination" / "report.json"
SOURCE_SHA256 = "076b6faf8fa276eb152f7d5133d66b405430f62a3c412228aa247db678c90234"
FIPS = """01 02 04 05 06 08 09 10 11 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27
28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56""".split()
STATES = tuple(f"0400000US{code}" for code in FIPS)
PAIR = ("0400000US41", "0400000US53")


def capacities(outbound, inbound):
    if (not outbound or outbound.keys() != inbound.keys()
            or any(type(x) is not int or x < 0 for d in (outbound, inbound)
                   for x in d.values())
            or sum(outbound.values()) != sum(inbound.values())):
        raise ValueError("expected matched nonnegative integer margins with equal totals")
    return tuple(sorted(outbound))


def verify_witness(outbound, inbound, fixed, rows):
    states = capacities(outbound, inbound)
    observed_out = dict.fromkeys(states, 0)
    observed_in = dict.fromkeys(states, 0)
    observed = {}
    for origin, destination, count in rows:
        cell = (origin, destination)
        if (origin not in outbound or destination not in inbound
                or origin == destination or cell in observed
                or type(count) is not int or count <= 0):
            raise ValueError("invalid sparse off-diagonal witness cell")
        observed[cell] = count
        observed_out[origin] += count
        observed_in[destination] += count
    if observed_out != outbound or observed_in != inbound:
        raise ValueError("witness does not reproduce both margins")
    if any(i not in outbound or j not in inbound or i == j
           or type(n) is not int or n < 0 or observed.get((i, j), 0) != n
           for (i, j), n in fixed.items()):
        raise ValueError("witness does not reproduce fixed cells")


def witness(outbound, inbound, fixed):
    """Assign fixed cells, then solve residual transport via integer max flow."""
    states = capacities(outbound, inbound)
    supply, demand = outbound.copy(), inbound.copy()
    for (i, j), n in fixed.items():
        if i not in supply or j not in demand or i == j or type(n) is not int or n < 0:
            raise ValueError("invalid fixed off-diagonal cell")
        supply[i] -= n
        demand[j] -= n
    if min(*supply.values(), *demand.values()) < 0:
        raise ValueError("fixed cells exceed margins")

    # Separate partitions even when the same geography appears on each side.
    source, sink = (2, ""), (3, "")
    residual = {v: {} for v in (source, sink, *((k, s) for k in (0, 1) for s in states))}

    def edge(u, v, n):
        residual[u][v], residual[v][u] = n, 0

    total = sum(supply.values())
    for i in states:
        edge(source, (0, i), supply[i])
        edge((1, i), sink, demand[i])
    for i in states:
        for j in states:
            if i != j and (i, j) not in fixed:
                edge((0, i), (1, j), min(supply[i], demand[j]))

    sent = 0
    while sent < total:
        pred = {source: None}
        queue = deque([source])
        while queue and sink not in pred:
            u = queue.popleft()
            for v, remaining in residual[u].items():
                if remaining and v not in pred:
                    pred[v] = u
                    queue.append(v)
        if sink not in pred:
            raise ValueError("no feasible table with the requested fixed cells")
        path = []
        v = sink
        while v != source:
            u = pred[v]
            path.append((u, v))
            v = u
        delta = min(residual[u][v] for u, v in path)
        for u, v in path:
            residual[u][v] -= delta
            residual[v][u] += delta
        sent += delta

    cells = dict(fixed)
    for j in states:
        for (k, i), n in residual[1, j].items():
            if k == 0 and n:
                cells[i, j] = n
    rows = [[i, j, n] for (i, j), n in sorted(cells.items()) if n]
    verify_witness(outbound, inbound, fixed, rows)
    return rows


def build_report():
    data = SOURCE.read_bytes()
    digest = sha256(data).hexdigest()
    if digest != SOURCE_SHA256:
        raise ValueError("origin/destination input hash differs from pinned packet")
    packet = json.loads(data)
    if packet["schema"] != "institutional-lab/acs-origin-destination/v1":
        raise ValueError("unexpected origin/destination packet schema")
    source_year = packet["years"]["2025"]
    totals = source_year["state_totals"]
    national = source_year["national_interstate_movers_by_age"]["1 year and over"]
    outbound = {state: entry["outbound"] for state, entry in totals.items()}
    inbound = {state: entry["inbound"] for state, entry in totals.items()}
    if (capacities(outbound, inbound) != STATES or type(national) is not int
            or sum(outbound.values()) != national):
        raise ValueError("wrong national universe or total")
    i, j = PAIR
    forward_cap = min(outbound[i], inbound[j])
    reverse_cap = min(outbound[j], inbound[i])
    corners = []
    for a, b in ((0, 0), (0, reverse_cap), (forward_cap, 0), (forward_cap, reverse_cap)):
        corners.append({
            "forward": a, "reverse": b, "net_toward_destination": a - b,
            "positive_cells": witness(outbound, inbound, {(i, j): a, (j, i): b}),
        })
    return {
        "schema": "institutional-lab/acs-route-identification/v1",
        "scope": "Exact identification bounds conditional on fixed ACS endpoint point estimates",
        "year": 2025, "source_sha256": digest,
        "national_interstate": national, "states_dc": len(STATES),
        "origin": i, "destination": j,
        "sharp_forward_bounds": [0, forward_cap],
        "sharp_reverse_bounds": [0, reverse_cap],
        "sharp_net_toward_destination_bounds": [-reverse_cap, forward_cap],
        "origin_net_fixed": inbound[i] - outbound[i],
        "corners": corners,
    }


if __name__ == "__main__":
    print(json.dumps(build_report(), sort_keys=True, separators=(",", ":")))
