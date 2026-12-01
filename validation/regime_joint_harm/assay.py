"""Ordinal harm envelopes on the frozen matched founder-deprivation panel."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json

from validation.regime_deprivation_robustness import assay as prior

SOURCE = prior.SOURCE
SHA = "d3ba606b7774e8b199c8c1aea6a1aa9aeaad5214446920a93e78305e0232b533"
CORNERS = {
    "both": (0, 0, 0, 1),
    "streak": (0, 1, 0, 1),
    "death": (0, 0, 1, 1),
    "either": (0, 1, 1, 1),
}
MEASURES = ("closed_level", "open_level", "exit_change")


def probabilities(matrix, score):
    """Expected loss in the off and on arms on a common founder roster."""
    n = sum(map(sum, matrix))
    off = sum(c * score[i] for i, row in enumerate(matrix) for c in row)
    on = sum(c * score[j] for row in matrix for j, c in enumerate(row))
    return F(off, n), F(on, n)


def corner_blocks(source):
    # Reuse the existing design, matrix, and denominator checks before reducing.
    prior.blocks(source)
    groups = {
        (e, seed, role, corner): [F(0), F(0)]
        for e, seed, role, corner in product(prior.ENVIRONMENTS, prior.SEEDS, prior.ROLES, CORNERS)
    }
    for p in source["pairs"]:
        for role, (corner, score) in product(prior.ROLES, CORNERS.items()):
            matrix = p["matrix_by_origin"][role]
            for i, mass in enumerate(probabilities(matrix, score)):
                groups[p["environment"], p["seed"], role, corner][i] += mass
    placements = len(prior.ROLES) * (len(prior.ROLES) - 1)
    return {k: tuple(t / placements for t in v) for k, v in groups.items()}


def comparison(blocks, comparator, omitted=(None, None)):
    result = {}
    for env, drop in zip(prior.ENVIRONMENTS, omitted, strict=True):
        seeds = [s for s in prior.SEEDS if s != drop]
        result[env] = cells = {measure: {} for measure in MEASURES}
        for corner in CORNERS:
            base, live = (sum(blocks[env, s, prior.ROLES[0], corner][a]
                              - blocks[env, s, comparator, corner][a] for s in seeds) / len(seeds)
                          for a in range(2))
            for measure, value in zip(MEASURES, (base, live, live - base), strict=True):
                cells[measure][corner] = value
    return result


def independent_open_both_gap(blocks, comparator):
    """Diagnostic: remove within-origin ecology death/streak dependence."""
    result = {}
    for env in prior.ENVIRONMENTS:
        mass = {}
        for role in (prior.ROLES[0], comparator):
            death, streak = (
                sum(blocks[env, seed, role, name][1] for seed in prior.SEEDS) / len(prior.SEEDS)
                for name in ("death", "streak")
            )
            mass[role] = death * streak
        result[env] = mass[prior.ROLES[0]] - mass[comparator]
    result["equal_ecology_mix"] = sum(result.values()) / len(result)
    return result


def envelope(values):
    lo, hi = min(values), max(values)
    if lo < 0 < hi:
        label = "sign_changes"
    elif lo == hi == 0:
        label = "tie"
    elif hi <= 0:
        label = "strictly_lower" if hi < 0 else "weakly_lower"
    else:
        label = "strictly_higher" if lo > 0 else "weakly_higher"
    return {"lower": lo, "upper": hi, "classification": label}


def compare_at_mix(cells, constrained_weight):
    abundant, constrained = (cells[e] for e in prior.ENVIRONMENTS)
    return {
        measure: {
            corner: (1 - constrained_weight) * abundant[measure][corner]
                    + constrained_weight * constrained[measure][corner]
            for corner in CORNERS
        }
        for measure in MEASURES
    }


def any_mix(cells, measure):
    return envelope([v for e in prior.ENVIRONMENTS for v in cells[e][measure].values()])


def build(data):
    digest = sha256(data).hexdigest()
    if digest != SHA:
        raise ValueError("expected pinned founder-deprivation report")
    blocks = corner_blocks(json.loads(data))
    results = {}
    for role in prior.ROLES[1:]:
        cells = comparison(blocks, role)
        cells["equal_ecology_mix"] = compare_at_mix(cells, F(1, 2))
        deletions = {measure: Counter() for measure in MEASURES}
        for omitted in product(prior.SEEDS, repeat=2):
            masked = comparison(blocks, role, omitted)
            for measure in MEASURES:
                deletions[measure][any_mix(masked, measure)["classification"]] += 1
        results[role] = {
            measure: {
                "by_ecology": {env: {
                    "corner_values": cell[measure],
                    "envelope": envelope(cell[measure].values()),
                } for env, cell in cells.items()},
                "any_common_ecology_mix": any_mix(cells, measure),
                "leave_one_seed_per_ecology_sign_counts": deletions[measure],
            }
            for measure in MEASURES
        }
        results[role]["open_level"]["both_if_independent"] = independent_open_both_gap(blocks, role)
    return {
        "schema": "institutional-lab/regime-joint-harm-envelope/v1",
        "parent_report_sha256": digest,
        "score_by_status_at_corners": CORNERS,
        "contrast": "neo-monarchy origin minus comparator origin; the same score and ecology weights apply to both",
        "units": "normalized harm per opening founder (exact fractions)",
        "matched_pairs": len(prior.ENVIRONMENTS) * len(prior.SEEDS) * 6,
        "comparisons": results,
        "new_worlds": 0,
        "empirical_evidence": False,
    }


def main():
    print(json.dumps(build(SOURCE.read_bytes()), indent=2, sort_keys=True, default=str))


if __name__ == "__main__":
    main()
