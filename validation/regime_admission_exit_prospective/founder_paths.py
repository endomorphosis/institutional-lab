"""Reconstruct founder crossing paths from the frozen admission-only trace, without worlds."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from validation.regime_admission_exit_prospective import score

HERE = Path(__file__).resolve().parent
ARCHIVE_SHA256 = "52cc513a7f130980add740af87787dcc6c5a56f709bbe1a2a8e972bb27bc3bc8"
RUNNER_SHA256 = "be8f2dedd739e8648e6cc0ece37dfd4a0548a941d99a4ca6468c881fc7e9598e"
PARTS = ("moved_alive_away", "moved_alive_home", "moved_dead")
METRICS = ("founders", "alive_never_moved", "dead_never_moved", "distinct_founder_movers",
           *PARTS, "ever_returned_home", "founder_crossings_beyond_first", "founder_crossings")


def _world_paths(arm, founders, original):
    location = dict(founders)
    crossings = Counter()
    returned = set()
    nonfounder = 0
    for _, alive, journal, _ in arm["ticks"]:
        for kind, origin, destination, household, _ in journal:
            if kind != score.COMMIT:
                continue
            for pid in household:
                if pid not in founders:
                    nonfounder += 1
                    continue
                if location[pid] != origin:
                    raise ValueError("founder crossing origin breaks journal continuity")
                location[pid] = destination
                crossings[pid] += 1
                if destination == founders[pid]:
                    returned.add(pid)

    origins = [Counter(dict.fromkeys(METRICS, 0)) for _ in original["origins"]]
    for (pid, home), live in zip(founders.items(), alive, strict=True):
        counts = origins[home]
        moves = crossings[pid]
        counts["founders"] += 1
        if not moves:
            counts["alive_never_moved" if live == "1" else "dead_never_moved"] += 1
            continue
        counts["distinct_founder_movers"] += 1
        counts["founder_crossings"] += moves
        counts["founder_crossings_beyond_first"] += moves - 1
        counts["ever_returned_home"] += pid in returned
        if live == "0":
            counts["moved_dead"] += 1
        elif home == location[pid]:
            counts["moved_alive_home"] += 1
        else:
            counts["moved_alive_away"] += 1

    for c, ref in zip(origins, original["origins"], strict=True):
        if (c["founders"] != ref["founders"]
                or c["distinct_founder_movers"] != ref["distinct_founder_movers"]
                or sum(c[k] for k in PARTS) != c["distinct_founder_movers"]
                or c["alive_never_moved"] + c["moved_alive_home"] + c["moved_alive_away"] != ref["founder_survivors"]
                or c["founder_crossings"] != c["distinct_founder_movers"] + c["founder_crossings_beyond_first"]
                or not c["moved_alive_home"] <= c["ever_returned_home"] <= c["founder_crossings_beyond_first"]):
            raise ArithmeticError("founder trajectory counts fail reconciliation")
    if sum(c["founder_crossings"] for c in origins) + nonfounder != original["world_movement"]["person_crossings"]:
        raise ArithmeticError("all-person crossings do not reconcile")
    return origins, nonfounder


def _scope(items, design):
    lo, hi = design["admission_policy_ceilings"]
    neo, *comparators = design["roles"]
    sums = defaultdict(Counter)
    nonfounder = Counter()
    for cell, origins, other in items:
        cap, gate = cell["admission_policy_ceiling"], cell["exit_enabled"]
        nonfounder[cap, gate] += other
        for role, c in zip(cell["placement"], origins, strict=True):
            sums[cap, gate, role].update(c)
    denominators = {c["founders"] for c in sums.values()}
    if len(denominators) != 1 or len(sums) != 4 * len(design["roles"]):
        raise ArithmeticError("unbalanced opening-founder denominators")
    n, = denominators
    if not n:
        raise ArithmeticError("empty founder scope")

    def effects(comp):
        def compute(m):
            def relative_exit_effect(cap):
                return ((sums[cap, True, neo][m] - sums[cap, False, neo][m])
                        - (sums[cap, True, comp][m] - sums[cap, False, comp][m]))
            return relative_exit_effect(hi) - relative_exit_effect(lo)

        changes = {m: compute(m) for m in ("distinct_founder_movers", *PARTS)}
        if changes["distinct_founder_movers"] != sum(changes[k] for k in PARTS):
            raise ArithmeticError("relative mover change does not decompose")
        return {
            "change_in_counts": changes,
            "change_per_opening_founder": {k: str(Fraction(v, n)) for k, v in changes.items()},
        }

    return {
        "founders_per_regime_ceiling_exit_arm": n,
        "by_comparator": {c: effects(c) for c in comparators},
        "arms": [{
            "admission_policy_ceiling": cap,
            "exit_enabled": gate,
            "nonfounder_crossings": nonfounder[cap, gate],
            "by_opening_regime": {r: dict(sums[cap, gate, r]) for r in design["roles"]},
        } for cap in (lo, hi) for gate in design["exit_enabled"]],
    }


def assess(archive):
    if sha256(archive).hexdigest() != ARCHIVE_SHA256:
        raise ValueError("analysis requires the exact retained Run 404 archive")
    raw = score.prior._unpack(archive)
    trace = score.base.parse(raw)
    if raw != score.prior._compact(trace):
        raise ValueError("trace is not its canonical logical byte representation")
    design = score._design()
    cells, _, pairs = score._collect(trace, design, RUNNER_SHA256)
    expected = iter(cells)
    items = []
    for block in trace["blocks"]:
        founders = score.prior._founder_roster(block["opening_founders"], design["founders_per_opening_origin"])
        for arm in block["arms"]:
            ref = next(expected)
            paths, other = _world_paths(arm, founders, ref)
            items.append((ref, paths, other))
    if next(expected, None) is not None:
        raise ArithmeticError("founder path and validated world coverage differ")
    return {
        "schema": "institutional-lab/admission-only-founder-paths/v1",
        "archive_sha256": ARCHIVE_SHA256,
        "validated_cells": len(cells),
        "exit_off_matched_pairs": pairs,
        "contrast": "ceiling36-minus-32 of neo-minus-comparator exit-on-minus-off",
        "pooled": _scope(items, design),
        "by_ecology": {env: _scope([x for x in items if x[0]["environment"] == env], design)
                       for env in design["environments"]},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE / "execution_trace.json.gz")
    parser.add_argument("--output", type=Path, help="new path, never overwritten")
    args = parser.parse_args()
    data = score.base._pretty(assess(args.archive.read_bytes()))
    if args.output is None:
        print(data.decode("utf-8"), end="")
    else:
        score.prior._publish(args.output, data)


if __name__ == "__main__":
    main()
