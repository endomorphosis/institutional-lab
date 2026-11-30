"""Reweight retained paired founder-deprivation matrices without running worlds."""
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path


SOURCE = Path(__file__).resolve().parent.parent / "regime_founder_deprivation" / "report.json"
ENVIRONMENTS = ("abundant", "constrained")
ROLES = ("neo_monarchy", "resident_vote", "hereditary")
SEEDS = tuple(range(880, 884))
STATES = ("alive_without_streak", "alive_with_streak", "dead_without_streak", "dead_with_streak")


def changes(matrix):
    if len(matrix) != 4 or any(len(row) != 4 for row in matrix):
        raise ValueError("expected a four-state paired matrix")
    if any(type(c) is not int or c < 0 for row in matrix for c in row):
        raise ValueError("expected nonnegative integer counts")
    n = sum(map(sum, matrix))
    if n != 10:
        raise ValueError("expected ten founding records per origin and pair")
    delta = [sum(matrix[i][j] - matrix[j][i] for i in range(4)) for j in range(4)]
    return delta[2] + delta[3], delta[1] + delta[3]


def blocks(source):
    if (source["schema"] != "institutional-lab/regime-founder-deprivation/v1"
            or tuple(source["status_order"]) != STATES or source["empirical_evidence"] is not False):
        raise ValueError("unexpected parent assay definition")
    expected = set(product(ENVIRONMENTS, SEEDS, permutations(ROLES)))
    seen = set()
    values = {(e, seed, role): [0, 0] for e, seed, role in product(ENVIRONMENTS, SEEDS, ROLES)}
    for p in source["pairs"]:
        env, seed, placement = p["environment"], p["seed"], tuple(p["placement"])
        key = (env, seed, placement)
        if key not in expected or key in seen:
            raise ValueError("unexpected or duplicated matched cell")
        seen.add(key)
        for role in ROLES:
            first, second = changes(p["matrix_by_origin"][role])
            values[env, seed, role][0] += first
            values[env, seed, role][1] += second
    if seen != expected:
        raise ValueError("incomplete matched panel")
    return values


def contrast(blocks_, comparator, excluded):
    result = []
    for env, excluded_seed in zip(ENVIRONMENTS, excluded, strict=True):
        kept = [seed for seed in SEEDS if seed != excluded_seed]
        result.append(tuple(
            Fraction(sum(blocks_[env, seed, ROLES[0]][k] - blocks_[env, seed, comparator][k]
                         for seed in kept), len(kept) * 60)
            for k in range(2)
        ))
    return tuple(result)


def envelope(corners):
    vals = [v for row in corners for v in row]
    lo, hi = min(vals), max(vals)
    return {
        "minimum": str(lo), "maximum": str(hi),
        "classification": (
            "strictly_less_harm" if hi < 0 else "strictly_more_harm" if lo > 0
            else "direction_depends_on_weights" if lo < 0 < hi
            else "all_equal" if lo == hi == 0
            else "weakly_less_harm" if hi == 0 else "weakly_more_harm"
        ),
    }


def crossing(corners, p):
    """Return the unique death-weight tie when it lies on [0, 1]."""
    death, streak = ((1 - p) * a + p * b for a, b in zip(*corners, strict=True))
    if death == streak:
        return {"all_death_weights_tie": death == 0, "unique_death_weight_tie": None}
    root = streak / (streak - death)
    return {"all_death_weights_tie": False, "unique_death_weight_tie":
            str(root) if 0 <= root <= 1 else None}


def build(source, digest):
    by_block = blocks(source)
    comparisons = {}
    for role in ROLES[1:]:
        corners = contrast(by_block, role, (None, None))
        deletions = []
        for a, b in product(SEEDS, repeat=2):
            result = envelope(contrast(by_block, role, (a, b)))
            deletions.append({"omitted_abundant_seed": a, "omitted_constrained_seed": b, **result})
        comparisons[role] = {
            "corners_by_ecology": {
                e: {"death_only": str(row[0]), "streak_only": str(row[1])}
                for e, row in zip(ENVIRONMENTS, corners, strict=True)
            },
            "full_weight_square": envelope(corners),
            "ties_at_selected_constrained_weights": {
                str(p): crossing(corners, p) for p in (Fraction(0), Fraction(1, 2), Fraction(1))
            },
            "paired_seed_block_deletions": deletions,
        }
    return {
        "schema": "institutional-lab/regime-deprivation-robustness/v1",
        "parent_report_sha256": digest,
        "contrast": "exit on-minus-off change: neo-monarchy origin minus comparator origin",
        "p": "weight on constrained ecology",
        "q": "weight on death rather than streak",
        "units": "event-rate change per founding record (exact fractions)",
        "comparisons": comparisons,
        "empirical_evidence": False,
    }


def main():
    data = SOURCE.read_bytes()
    print(json.dumps(build(json.loads(data), sha256(data).hexdigest()), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
