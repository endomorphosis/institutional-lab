"""Pair opening-founder first crossings under the two frozen admission ceilings."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

from validation.regime_admission_exit_prospective import founder_paths, score

HERE = Path(__file__).resolve().parent
SCORE_SHA256 = "22b04a0c2b7838a12076ced35d881578438f4c0b366748b9953e6333c23d2d45"
FIELDS = (
    "neither", "tight_only", "wide_only", "both",
    "both_changed_first_tick", "both_changed_first_destination",
    "tight_ever_policy_denied", "tight_denied_only_after_first",
    "tight_denied_before_first_then_crossed", "tight_denied_never_crossed",
    "wide_only_with_tight_policy_denial", "wide_only_to_tight_denied_destination",
    "lost_min_without_matching", "lost_max_without_matching",
)


def observed(arm, founders):
    """Follow ordered events; use the opening roster rather than mutable households."""
    position = dict(founders)
    first = {}
    denied = {}
    pre_first = {}
    for tick, (_, _, journal, _) in enumerate(arm["ticks"], 1):
        for kind, origin, destination, household, _ in journal:
            for pid in household:
                if pid not in founders:
                    continue
                if position[pid] != origin:
                    raise ValueError("founder request origin breaks ordered journal continuity")
                if kind == score.COMMIT:
                    first.setdefault(pid, (tick, destination))
                    position[pid] = destination
                elif kind == score.POLICY:
                    denied.setdefault(pid, set()).add(destination)
                    if pid not in first:
                        pre_first.setdefault(pid, set()).add(destination)
    return first, denied, pre_first


def paired_counts(ids, tight, wide):
    ids = tuple(ids)
    tf, td, tp = tight
    wf, _, _ = wide
    counts = Counter(dict.fromkeys(FIELDS, 0))
    for pid in ids:
        left = tf.get(pid)
        right = wf.get(pid)
        if left is not None and right is not None:
            counts["both"] += 1
            counts["both_changed_first_tick"] += left[0] != right[0]
            counts["both_changed_first_destination"] += left[1] != right[1]
        elif left is not None:
            counts["tight_only"] += 1
        elif right is not None:
            counts["wide_only"] += 1
            counts["wide_only_with_tight_policy_denial"] += pid in td
            counts["wide_only_to_tight_denied_destination"] += right[1] in td.get(pid, ())
        else:
            counts["neither"] += 1
        if pid in td:
            counts["tight_ever_policy_denied"] += 1
            if left is None:
                counts["tight_denied_never_crossed"] += 1
            elif pid in tp:
                counts["tight_denied_before_first_then_crossed"] += 1
            else:
                counts["tight_denied_only_after_first"] += 1

    low = counts["tight_only"] + counts["both"]
    high = counts["wide_only"] + counts["both"]
    counts["lost_min_without_matching"] = max(0, low - high)
    counts["lost_max_without_matching"] = min(low, len(ids) - high)
    if not counts["lost_min_without_matching"] <= counts["tight_only"] <= counts["lost_max_without_matching"]:
        raise ArithmeticError("matched count outside sharp marginal bounds")
    return counts


def scope(items, reference, design):
    lo, hi = design["admission_policy_ceilings"]
    totals = {role: Counter() for role in design["roles"]}
    for row in items:
        for role, part in row["by_opening_regime"].items():
            totals[role].update(part)
    n = reference["opening_founders_per_origin_per_ceiling_exit_arm"]
    mover = "distinct_founder_movers"
    original = {
        (a["admission_policy_ceiling"], a["exit_enabled"]): a for a in reference["absolute_arms"]
    }
    for role, c in totals.items():
        if sum(c[k] for k in FIELDS[:4]) != n:
            raise ArithmeticError("paired founders do not reconcile")
        for cap, field in ((lo, "tight_only"), (hi, "wide_only")):
            arm = original[cap, True]["founder_totals_by_opening_regime"]
            off = original[cap, False]["founder_totals_by_opening_regime"]
            if arm[role][mover] != c[field] + c["both"] or off[role][mover] != 0:
                raise ArithmeticError("paired first crossing counts do not match original score")
        if c["tight_ever_policy_denied"] != sum(c[k] for k in (
            "tight_denied_only_after_first", "tight_denied_before_first_then_crossed",
            "tight_denied_never_crossed",
        )):
            raise ArithmeticError("denied founders do not partition")
    neo, *comparators = design["roles"]
    contrasts = {}
    for comparator in comparators:
        gained = totals[neo]["wide_only"] - totals[comparator]["wide_only"]
        lost = totals[neo]["tight_only"] - totals[comparator]["tight_only"]
        net = Fraction(gained - lost, n)
        published = reference["per_comparator"][comparator]["secondary"][mover]
        if score.base._signed(net) != published["ceiling36_minus_ceiling32"]:
            raise ArithmeticError("net paired change does not reconcile")
        contrasts[comparator] = {
            "neo_minus_comparator_wide_only": gained,
            "neo_minus_comparator_tight_only": lost,
            "net_change_per_opening_founder": str(net),
        }
    return {
        "founders_per_regime": n,
        "tight_policy_denial_events_all_households":
            original[lo, True]["native_world_movement_totals"]["policy_capacity_rejected_requests"],
        "by_opening_regime": {r: dict(c) for r, c in totals.items()},
        "relative_change": contrasts,
    }


def assess(archive, original_score):
    if sha256(archive).hexdigest() != founder_paths.ARCHIVE_SHA256:
        raise ValueError("analysis requires the exact retained admission-only archive")
    if sha256(original_score).hexdigest() != SCORE_SHA256:
        raise ValueError("analysis requires the exact retained admission-only score")
    reference = score.score_trace(archive, expected_runner_sha256=founder_paths.RUNNER_SHA256)
    if score.base._pretty(reference) != original_score:
        raise ValueError("validated score did not reproduce the retained bytes")
    trace = score.base.parse(score.prior._unpack(archive))
    design = score.protocol.load_design()
    lo, hi = design["admission_policy_ceilings"]
    items = []
    for block in trace["blocks"]:
        founders = score.prior._founder_roster(block["opening_founders"], design["founders_per_opening_origin"])
        # The original score validated exact coverage and closed-exit projections.
        arms = {
            (tuple(a["placement"]), a["admission_policy_ceiling"]): observed(a, founders)
            for a in block["arms"] if a["exit_enabled"]
        }
        for placement in design["placements"]:
            key = tuple(placement)
            items.append({
                "environment": block["environment"],
                "seed": block["seed"],
                "by_opening_regime": {
                    role: paired_counts((pid for pid, home in founders.items() if home == site),
                                        arms[key, lo], arms[key, hi])
                    for site, role in enumerate(placement)
                },
            })
    return {
        "schema": "institutional-lab/admission-only-ceiling-churn/v1",
        "archive_sha256": founder_paths.ARCHIVE_SHA256,
        "prior_score_sha256": SCORE_SHA256,
        "validated_cells": reference["validated_cells"],
        "matched_exit_on_pairs": len(items),
        "pooled": scope(items, reference["pooled"], design),
        "by_ecology": {
            env: scope([r for r in items if r["environment"] == env], ref, design)
            for env, ref in reference["by_ecology"].items()
        },
        "by_ecology_seed": [
            {"environment": ref["environment"], "seed": ref["seed"], **scope(
                [r for r in items if (r["environment"], r["seed"]) == (ref["environment"], ref["seed"])],
                ref, design,
            )}
            for ref in reference["by_ecology_seed_block"]
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, default=HERE / "execution_trace.json.gz")
    parser.add_argument("--prior-score", type=Path, default=HERE / "execution_score.json")
    parser.add_argument("--output", type=Path, help="new path, never overwritten")
    args = parser.parse_args()
    data = score.base._pretty(assess(args.archive.read_bytes(), args.prior_score.read_bytes()))
    if args.output is None:
        print(data.decode("utf-8"), end="")
    else:
        score.prior._publish(args.output, data)


if __name__ == "__main__":
    main()
