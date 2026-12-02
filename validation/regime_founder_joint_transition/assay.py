"""Sharp paired harm-transition bounds preserving each arm's joint status counts."""

from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json

from validation.regime_deprivation_robustness import assay as prior
from validation.regime_founder_incidence.assay import SHA

K = range(4)
# Status bits: two = death, one = streak. A strict move can change one
# or both bits, but may not move one up and the other down.
EVENTS = {
    "worsened": frozenset((i, j) for i, j in product(K, repeat=2) if i != j and (i & j) == i),
    "improved": frozenset((i, j) for i, j in product(K, repeat=2) if i != j and (i & j) == j),
    "opposed": frozenset(((1, 2), (2, 1))),
    "unchanged": frozenset((i, i) for i in K),
}
ALL = frozenset(product(K, repeat=2))


def most_hits(off, on, event):
    """Maximum number of event edges in a complete integral coupling."""
    left = [i for i in K for _ in range(off[i])]
    right = [j for j in K for _ in range(on[j])]
    assigned = {}

    def augment(li, seen):
        for rj, j in enumerate(right):
            if rj in seen or (left[li], j) not in event:
                continue
            seen.add(rj)
            if rj not in assigned or augment(assigned[rj], seen):
                assigned[rj] = li
                return True
        return False

    for li in range(len(left)):
        augment(li, set())

    # Certify optimality against a cover of all event edges. Each subset
    # of left statuses gives a cover: left outside it, right neighbors of it.
    cover = min(
        sum(off[i] for i in K if not (mask >> i & 1))
        + sum(on[j] for j in {j for i, j in event if mask >> i & 1})
        for mask in range(16)
    )
    if len(assigned) != cover or len(set(assigned.values())) != cover:
        raise ArithmeticError("event matching failed its cover certificate")
    # The removed records can be bijected arbitrarily on the complete graph.
    # Such a completion cannot add event edges without contradicting the cover.
    return cover


def cell(matrix, event):
    prior.changes(matrix)
    off = list(map(sum, matrix))
    on = list(map(sum, zip(*matrix, strict=True)))
    n = sum(off)
    matched = sum(matrix[i][j] for i, j in event)
    lo = n - most_hits(off, on, ALL - event)
    hi = most_hits(off, on, event)
    if not 0 <= lo <= matched <= hi <= n:
        raise ArithmeticError("matched transition outside feasible envelope")
    return dict(founders=n, matched=matched, minimum=lo, maximum=hi)


def build(data):
    if sha256(data).hexdigest() != SHA:
        raise ValueError("expected pinned founder-deprivation report")
    source = json.loads(data)
    prior.blocks(source)
    totals = defaultdict(Counter)
    for pair in source["pairs"]:
        for role, (name, event) in product(prior.ROLES, EVENTS.items()):
            result = cell(pair["matrix_by_origin"][role], event)
            totals[pair["environment"], role, name].update(result)
            totals["equal_ecology_mix", role, name].update(result)
    rows, gaps = {}, {}
    for scope in (*prior.ENVIRONMENTS, "equal_ecology_mix"):
        rows[scope] = {r: {k: dict(totals[scope, r, k]) for k in EVENTS} for r in prior.ROLES}
        gaps[scope] = {}
        for rival in prior.ROLES[1:]:
            gaps[scope][rival] = {}
            for k in EVENTS:
                a, b = (rows[scope][r][k] for r in (prior.ROLES[0], rival))
                n = a["founders"]
                if n != b["founders"] or n <= 0:
                    raise ArithmeticError("expected positive equal origin denominators")
                gaps[scope][rival][k] = {
                    "matched_gap": Fraction(a["matched"] - b["matched"], n),
                    "minimum_without_matching": Fraction(a["minimum"] - b["maximum"], n),
                    "maximum_without_matching": Fraction(a["maximum"] - b["minimum"], n),
                }
    return {
        "schema": "institutional-lab/regime-founder-joint-transition/v1",
        "parent_report_sha256": SHA,
        "matched_pairs": len(source["pairs"]),
        "rematching": "preserve joint-status counts per arm within ecology, seed, placement and origin",
        "scope": "sharp for each transition class separately; simultaneous extrema not implied",
        "status_edges": {k: sorted(v) for k, v in EVENTS.items()},
        "counts": rows,
        "neo_minus_comparator": gaps,
        "new_worlds": 0,
        "empirical_evidence": False,
    }


def main():
    print(json.dumps(build(prior.SOURCE.read_bytes()), sort_keys=True, indent=2, default=str))


if __name__ == "__main__":
    main()
