"""Exact reserve need with local carry and capped same-quarter cash clearing."""
from collections import deque
from fractions import Fraction
import hashlib
import json

from .reserve import EXTRACT, FILES, STATES, export, load, required_reserve

SCHEMA = "institutional-lab/qtax-capped-clearing/v1"


def _solve_network(arcs, size, source, sink):
    """Integer Dinic, returning actual forward flows and source cut side."""
    g = [[] for _ in range(size)]
    originals = []
    for u, v, cap in arcs:
        edge = [v, cap, len(g[v])]
        originals.append(edge)
        g[v].append([u, 0, len(g[u])])
        g[u].append(edge)
    total = 0
    while True:
        depth = [-1]*size
        depth[source] = 0
        queue = deque([source])
        while queue:
            u = queue.popleft()
            for v, c, _ in g[u]:
                if c and depth[v] < 0:
                    depth[v] = depth[u]+1
                    queue.append(v)
        if depth[sink] < 0:
            break
        offsets = [0]*size

        def ship(u, limit):
            if u == sink:
                return limit
            while offsets[u] < len(g[u]):
                edge = g[u][offsets[u]]
                v, cap, back = edge
                if cap and depth[v] == depth[u]+1:
                    sent = ship(v, min(cap, limit))
                    if sent:
                        edge[1] -= sent
                        g[v][back][1] += sent
                        return sent
                offsets[u] += 1
            return 0

        limit = sum(c for _, c, _ in g[source])
        while (sent := ship(source, limit)):
            total += sent
    cut = {i for i, d in enumerate(depth) if d >= 0}
    if sum(c for u, v, c in arcs if u in cut and v not in cut) != total:
        raise ArithmeticError("residual cut does not certify the flow value")
    return total, [a[2]-e[1] for a, e in zip(arcs, originals)], sorted(cut)


def least_reserve(receipts, annual_due, caps):
    """Inputs keyed by jurisdiction. Receipts/annual due are unscaled integers.

    Caps are the maximum gross incoming and gross outgoing cash per quarter
    for each jurisdiction, in fourfold scaled units. Cash allocation is best
    case with the whole four-quarter path known. Both sending and receiving
    are allowed in the same quarter, with all local accounts cleared together.
    """
    if any(type(m) is not dict for m in (receipts, annual_due, caps)) or not (
            1 <= len(receipts) <= 50 and receipts.keys() == annual_due.keys() == caps.keys()):
        raise ValueError("1..50 matched jurisdiction sets required")
    if any(type(k) is not str or not 1 <= len(k) <= 64 for k in receipts):
        raise ValueError("bounded string jurisdiction names required")
    names = sorted(receipts)
    local = {s: required_reserve(receipts[s], annual_due[s]) for s in names}
    if any(type(caps[s]) is not int or not 0 <= caps[s] <= 10**15 for s in names):
        raise ValueError("caps must be bounded nonnegative integers in scaled units")
    if any(x > 10**12 for s in names for x in (*receipts[s], annual_due[s])):
        raise ValueError("receipt and due magnitudes exceed solver bounds")

    source, sink, opening = 0, 1, 2
    hubs = list(range(3, 7))
    pos = {(s, q): 7+i*4+q for i, s in enumerate(names) for q in range(4)}
    labels = ["source", "sink", "opening", *[f"clearing:{q+1}" for q in range(4)],
              *[f"cash:{s}:{q+1}" for s in names for q in range(4)]]
    due_total = 4*sum(annual_due.values())
    arcs = [(source, opening, 0)]
    indexes = {}

    def edge(key, u, v, cap):
        indexes[key] = len(arcs)
        arcs.append((u, v, cap))

    for s in names:
        edge((s, "opening"), opening, pos[s, 0], due_total)
        for q, r in enumerate(receipts[s]):
            cash = pos[s, q]
            edge((s, q, "receipt"), source, cash, 4*r)
            edge((s, q, "due"), cash, sink, annual_due[s])
            edge((s, q, "sent"), cash, hubs[q], caps[s])
            edge((s, q, "received"), hubs[q], cash, caps[s])
            if q < 3:
                edge((s, q, "carry"), cash, pos[s, q+1], due_total)

    def run(cap):
        arcs[0] = (source, opening, cap)
        return _solve_network(arcs, len(labels), source, sink)

    separate = sum(x["required_reserve_x4"] for x in local.values())
    lo, hi = 0, separate
    while lo < hi:
        mid = (lo+hi)//2
        if run(mid)[0] == due_total:
            hi = mid
        else:
            lo = mid+1
    best = lo
    covered, flow, _ = run(best)
    if covered != due_total or flow[0] != best:
        raise ArithmeticError("optimal reserve did not cover all obligations")
    cut_record = None
    if best:
        covered_less, _, cut = run(best-1)
        if covered_less >= due_total:
            raise ArithmeticError("smaller opening reserve should be infeasible")
        cut_record = dict(opening_x4=best-1, capacity_x4=covered_less,
                          source_side=[labels[i] for i in cut])

    # Expand the flow witness with all unused receipts kept in local cash.
    # The clearing hub does not retain any balance.
    ledgers = {}
    for s in names:
        capital = wallet = flow[indexes[s, "opening"]]
        trajectory = []
        for q, r in enumerate(receipts[s]):
            sent = flow[indexes[s, q, "sent"]]
            received = flow[indexes[s, q, "received"]]
            paid = flow[indexes[s, q, "due"]]
            wallet += 4*r + received - sent - paid
            if wallet < 0 or paid != annual_due[s] or not (
                    0 <= sent <= caps[s] and 0 <= received <= caps[s]):
                raise ArithmeticError("nonconforming local cash witness")
            trajectory.append(dict(receipt=4*r, due=paid, sent=sent, received=received, end=wallet))
        ledgers[s] = dict(opening_x4=capital, quarters_x4=trajectory)
    charged = sum(l["opening_x4"] for l in ledgers.values())
    if charged != best:
        raise ArithmeticError("opening reserve allocation does not reconcile")
    sent = []
    for q in range(4):
        gross = sum(l["quarters_x4"][q]["sent"] for l in ledgers.values())
        if gross != sum(l["quarters_x4"][q]["received"] for l in ledgers.values()):
            raise ArithmeticError("clearing cash did not reconcile")
        sent.append(gross)
    return dict(required_reserve_x4=best, obligations_x4=due_total,
                separate_reserve_x4=separate, previous_quantum_cut=cut_record,
                quarterly_gross_sent_x4=sent, ledgers=ledgers)


def build(data):
    periods = tuple(FILES)
    windows = {}
    for k in range(5):
        span = periods[k:k+4]
        receipts = {s: [data[p, s][0] for p in span] for s in STATES}
        due = {s: sum(x) for s, x in receipts.items()}
        pooled = required_reserve([sum(x[i] for x in receipts.values()) for i in range(4)],
                                  sum(due.values()))["required_reserve_x4"]
        panels = []
        for rate in (Fraction(0), Fraction(1, 400), Fraction(1, 100), Fraction(1, 20), None):
            caps = {s: int(4*due[s]*rate) if rate is not None else 4*sum(due.values())
                    for s in STATES}
            result = least_reserve(receipts, due, caps)
            ledger_bytes = json.dumps(result.pop("ledgers"), sort_keys=True, separators=(",", ":")).encode()
            panels.append(dict(cap_share=str(rate) if rate is not None else "unrestricted",
                               ledger_sha256=hashlib.sha256(ledger_bytes).hexdigest(), **result))
        needs = [p["required_reserve_x4"] for p in panels]
        if needs != sorted(needs, reverse=True) or needs[0] != panels[0]["separate_reserve_x4"] or needs[-1] != pooled:
            raise ArithmeticError("zero-cap, nesting or frictionless limit failed")
        windows[span[0]] = dict(quarters=list(span), pooled_reserve_x4=pooled, panels=panels)
    return dict(schema=SCHEMA, role="measured tax receipts and stipulated expense/transfer regimes",
                units="four times nominal thousands of USD", windows=windows,
                collections_sha256=hashlib.sha256(export(data).encode()).hexdigest(),
                empirically_calibrated_caps=False, actual_reserves_estimated=False,
                whole_society_validated=False)


if __name__ == "__main__":
    print(json.dumps(build(load(EXTRACT.read_text())), indent=2, sort_keys=True))
