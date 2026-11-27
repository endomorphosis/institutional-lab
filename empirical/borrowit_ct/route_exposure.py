"""Sharp endpoint certificates for traffic on hypothetical incentive-sensitive routes."""

import argparse
import csv
import io
import json
from collections import deque
from fractions import Fraction as F
from hashlib import sha256

from empirical.borrowit_ct.aggregation import displayed_label
from empirical.borrowit_ct.audit import EXTRACT_SHA256, SOURCE, load
from empirical.borrowit_ct.budget_sensitivity import (
    ALTERNATIVE_DOLLARS, HYPOTHETICAL_COST_CENTS, RETAINED_DOLLARS, rescale,
)
from empirical.borrowit_ct.marginal import one_loan, weights

LEDGERS = ("raw", "waterbury_sensitivity")
POLICIES = ("distinct_rows", "distinct_displayed_prefixes")


def fixture(records, ledger):
    if ledger not in LEDGERS:
        raise ValueError("unknown source sensitivity")
    w = weights(records, ledger == "waterbury_sensitivity")
    names = tuple(w)
    supplies = tuple(l for l, _ in w.values())
    demands = tuple(r["borrowed"] for r in records)
    gross, net = sum(supplies), sum(max(0, n) for _, n in w.values())
    gap = sum(demands)-gross
    if gap < 0:
        raise ValueError("this completion only allows an unclassified balancing supplier")
    affected = set()
    for i, left in enumerate(names):
        for j, right in enumerate(names):
            if i == j:
                continue
            marginal = one_loan(w[left], w[right], gross, net)["lender_total_cents_delta"]
            if (rescale(marginal, ALTERNATIVE_DOLLARS) <= HYPOTHETICAL_COST_CENTS <
                    rescale(marginal, RETAINED_DOLLARS)):
                affected.add((i, j))
    return names, supplies+(gap,), demands, affected


def eligible(names, policy):
    if policy not in POLICIES:
        raise ValueError("unknown eligibility sensitivity")
    prefixes = tuple(map(displayed_label, names))
    return lambda i, j: i == len(names) or (
        i != j and (policy == "distinct_rows" or prefixes[i] != prefixes[j])
    )


def flow(supplies, demands, allowed):
    """Deterministic integral max flow; only used to construct the certificates."""
    m, n = len(supplies), len(demands)
    start, end = m+n, m+n+1
    edges = [[] for _ in range(end+1)]

    def add(u, v, cap):
        forward = [v, len(edges[v]), cap]
        edges[v].append([u, len(edges[u]), 0])
        edges[u].append(forward)
        return forward

    for i, s in enumerate(supplies):
        if s > 0:
            add(start, i, s)
    for j, d in enumerate(demands):
        if d > 0:
            add(m+j, end, d)
    tracked = [
        (i, j, add(i, m+j, min(s, d)))
        for i, s in enumerate(supplies) if s > 0
        for j, d in enumerate(demands) if d > 0 and allowed(i, j)
    ]

    required = sum(demands)
    while True:
        levels = [-1]*(end+1)
        levels[start] = 0
        q = deque([start])
        while q:
            u = q.popleft()
            for v, _, cap in edges[u]:
                if cap and levels[v] < 0:
                    levels[v] = levels[u]+1
                    q.append(v)
        if levels[end] < 0:
            break
        cursor = [0]*(end+1)

        def send(u, available):
            if u == end:
                return available
            while cursor[u] < len(edges[u]):
                edge = edges[u][cursor[u]]
                v, back, cap = edge
                if cap and levels[v] == levels[u]+1:
                    used = send(v, min(cap, available))
                    if used:
                        edge[2] -= used
                        edges[v][back][2] += used
                        return used
                cursor[u] += 1
            return 0

        while send(start, required):
            pass
    return [(i, j, edges[v][back][2])
            for i, j, (v, back, _) in tracked if edges[v][back][2]]


def verify_witness(supplies, demands, allowed, affected, certificate):
    """Read all cells, enforce edge constraints and both margins, return exposure."""
    out = [0]*len(supplies)
    inc = [0]*len(demands)
    seen = set()
    volume = 0
    for i, j, v in certificate:
        if (any(type(k) is not int for k in (i, j, v)) or v <= 0 or
                not (0 <= i < len(out) and 0 <= j < len(inc)) or
                (i, j) in seen or not allowed(i, j)):
            raise ValueError("certificate must contain unique, positive eligible cells")
        seen.add((i, j))
        out[i] += v
        inc[j] += v
        if (i, j) in affected:
            volume += v
    if tuple(out) != tuple(supplies) or tuple(inc) != tuple(demands):
        raise ValueError("certificate margins do not equal the input ledger")
    return volume


def endpoints(supplies, demands, allowed, affected):
    excluded = lambda i, j: allowed(i, j) and (i, j) not in affected
    marked = lambda i, j: allowed(i, j) and (i, j) in affected
    low = flow(supplies, demands, excluded)
    first = flow(supplies, demands, marked)
    remaining_out, remaining_in = list(supplies), list(demands)
    for i, j, v in first:
        remaining_out[i] -= v
        remaining_in[j] -= v
    high = sorted(first + flow(remaining_out, remaining_in, excluded))
    lo = verify_witness(supplies, demands, allowed, affected, low)
    hi = verify_witness(supplies, demands, allowed, affected, high)
    affected_lenders = sorted({i for i, j in affected if allowed(i, j)})
    cap = sum(supplies[i] for i in affected_lenders)
    if lo != 0 or hi != cap:
        raise ValueError("the constructed endpoints did not certify both bounds")
    return low, high, affected_lenders


def report_and_certificate():
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, lineterminator="\n")
    writer.writerow(("ledger_index", "policy_index", "endpoint_index", "lender_index", "home_index", "loans"))
    cases = {}
    source = load()
    for ledger_id, ledger in enumerate(LEDGERS):
        names, supplies, demands, affected = fixture(source, ledger)
        cases[ledger] = {}
        for policy_id, policy in enumerate(POLICIES):
            allowed = eligible(names, policy)
            low, high, marked_lenders = endpoints(supplies, demands, allowed, affected)
            gross = sum(supplies[:-1])
            cap = sum(supplies[i] for i in marked_lenders)
            for side, witness in enumerate((low, high)):
                writer.writerows((ledger_id, policy_id, side, i, j, v) for i, j, v in witness)
            cases[ledger][policy] = {
                "reported_lent": gross,
                "reported_borrowed": sum(demands),
                "unclassified_balancing_supply": supplies[-1],
                "allowed_sensitive_pairs": sum(allowed(i, j) for i, j in affected),
                "affected_lenders_and_reported_supply": {names[i]: supplies[i] for i in marked_lenders},
                "min_sensitive_volume": 0,
                "max_sensitive_volume": cap,
                "max_share_of_reported_lent": F(cap, gross),
                "lower_certificate_cells": len(low),
                "upper_certificate_cells": len(high),
            }
    certificate = stream.getvalue()
    report = {
        "scope": "Feasible completions under stated graph assumptions, not observed traffic or responses.",
        "source": SOURCE,
        "source_projection_sha256": EXTRACT_SHA256,
        "synthetic_cost_cents": HYPOTHETICAL_COST_CENTS,
        "certificate_index_order": {"ledger": LEDGERS, "policy": POLICIES,
                                    "endpoint": ("lower", "upper")},
        "routes_use_zero_based_source_row_order": True,
        "unclassified_lender_index": len(source),
        "certificate_sha256": sha256(certificate.encode()).hexdigest(),
        "cases": cases,
    }
    return report, certificate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--certificate", action="store_true")
    args = parser.parse_args()
    report, certificate = report_and_certificate()
    if args.certificate:
        print(certificate, end="")
    else:
        print(json.dumps(report, indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
