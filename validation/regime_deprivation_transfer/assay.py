"""Exact retrospective train/held-seed sign transport, from retained founder matrices only."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from validation.regime_deprivation_robustness.assay import (
    ENVIRONMENTS, ROLES, SEEDS, SOURCE, blocks, contrast,
)


SOURCE_SHA256 = "d3ba606b7774e8b199c8c1aea6a1aa9aeaad5214446920a93e78305e0232b533"
SOURCE_RELPATH = "validation/regime_founder_deprivation/report.json"
WEIGHTS = (Fraction(0), Fraction(1, 2), Fraction(1))
CLASSES = ("strict_same_sign", "strict_opposite_signs", "fit_tie_only", "held_tie_only", "both_tie")


def _exact(value):
    if type(value) not in (int, Fraction):
        raise ValueError("affine endpoints must be exact rationals")
    return Fraction(value)


def _affine(ends, q):
    return (1-q)*ends[0] + q*ends[1]


def _root(ends):
    a, b = ends
    if a == b:
        return None
    root = a/(a-b)
    return root if 0 <= root <= 1 else None


def _sign(value):
    return "negative" if value < 0 else "positive" if value > 0 else "zero"


def _label(fit, held):
    sf, sh = _sign(fit), _sign(held)
    relationship = (
        "both_tie" if sf == sh == "zero" else "fit_tie_only" if sf == "zero"
        else "held_tie_only" if sh == "zero" else "strict_same_sign" if sf == sh else "strict_opposite_signs"
    )
    return {"fit_sign": sf, "held_sign": sh, "relationship": relationship}


def _function_profile(ends):
    lo, hi = min(ends), max(ends)
    if lo == hi == 0:
        shape = "identically_zero"
    elif lo > 0:
        shape = "strictly_positive"
    elif hi < 0:
        shape = "strictly_negative"
    elif lo == 0:
        shape = "positive_except_endpoint_tie"
    elif hi == 0:
        shape = "negative_except_endpoint_tie"
    else:
        shape = "interior_sign_crossing"
    root = _root(ends)
    return {
        "streak_only_q0": str(ends[0]), "death_only_q1": str(ends[1]),
        "shape_on_closed_weight_domain": shape, "unique_root_in_domain": str(root) if root is not None else None,
    }


def compare_affine(fit, held):
    """Compare exact affine contrasts specified by (q=0 streak endpoint, q=1 death endpoint)."""
    if len(fit) != 2 or len(held) != 2:
        raise ValueError("expected two endpoints for each affine contrast")
    fit = tuple(map(_exact, fit))
    held = tuple(map(_exact, held))
    points = sorted({Fraction(0), Fraction(1), *(r for r in (_root(fit), _root(held)) if r is not None)})
    cells = {"point_cells": [], "open_interval_cells": []}
    length = {key: Fraction(0) for key in CLASSES}
    for point in points:
        cells["point_cells"].append({"q": str(point), **_label(_affine(fit, point), _affine(held, point))})
    for a, b in zip(points, points[1:]):
        q = (a+b)/2
        rel = _label(_affine(fit, q), _affine(held, q))
        cells["open_interval_cells"].append({"left": str(a), "right": str(b), **rel})
        length[rel["relationship"]] += b-a
    if sum(length.values()) != 1:
        raise ValueError("affine sign partition did not cover weight domain")
    return {
        "fit": _function_profile(fit),
        "held": _function_profile(held),
        **cells,
        "weight_domain_lengths_by_relationship": {label: str(value) for label, value in length.items()},
        "at_reference_weights": {
            str(q): {
                "fit_rate_contrast": str(_affine(fit, q)), "held_rate_contrast": str(_affine(held, q)),
                **_label(_affine(fit, q), _affine(held, q)),
            }
            for q in WEIGHTS
        },
    }


def _endpoints(eco_death_streak):
    death, streak = [sum(v)/2 for v in zip(*eco_death_streak, strict=True)]
    return streak, death


def _split(by_block, comparator, held_seeds):
    fit_ecologies = contrast(by_block, comparator, held_seeds)
    held_ecologies = tuple(tuple(
        Fraction(by_block[env, seed, ROLES[0]][k] - by_block[env, seed, comparator][k], 60)
        for k in range(2)
    ) for env, seed in zip(ENVIRONMENTS, held_seeds, strict=True))
    if any(tuple((3*a+b)/4 for a, b in zip(f, h, strict=True)) != parent for f, h, parent in zip(
        fit_ecologies, held_ecologies, contrast(by_block, comparator, (None, None)), strict=True
    )):
        raise ValueError("held and fit ecologies do not reconcile to parent")
    return {
        "held_seeds": dict(zip(ENVIRONMENTS, held_seeds, strict=True)),
        "fit_by_ecology": {env: {"death": str(a), "streak": str(b)}
                           for env, (a, b) in zip(ENVIRONMENTS, fit_ecologies, strict=True)},
        "held_by_ecology": {env: {"death": str(a), "streak": str(b)}
                            for env, (a, b) in zip(ENVIRONMENTS, held_ecologies, strict=True)},
        **compare_affine(_endpoints(fit_ecologies), _endpoints(held_ecologies)),
    }


def _summary(splits):
    opposite = [Fraction(row["weight_domain_lengths_by_relationship"]["strict_opposite_signs"]) for row in splits]
    return {
        "fit_shapes": dict(Counter(row["fit"]["shape_on_closed_weight_domain"] for row in splits)),
        "held_shapes": dict(Counter(row["held"]["shape_on_closed_weight_domain"] for row in splits)),
        "splits_with_positive_strict_opposition_length": sum(value > 0 for value in opposite),
        "strict_opposition_length_across_splits": {
            "minimum": str(min(opposite)), "maximum": str(max(opposite)), "arithmetic_mean": str(sum(opposite)/len(opposite)),
        },
        "reference_weight_relationship_counts": {str(q): dict(Counter(
            row["at_reference_weights"][str(q)]["relationship"] for row in splits
        )) for q in WEIGHTS},
    }


def build(source):
    by_block = blocks(source)
    paired_splits = list(product(SEEDS, repeat=2))
    comparisons = {}
    for comparator in ROLES[1:]:
        split_rows = [_split(by_block, comparator, pair) for pair in paired_splits]
        comparisons[comparator] = {
            "full_panel_equal_ecology_endpoints": _function_profile(_endpoints(contrast(
                by_block, comparator, (None, None)
            ))),
            "summary": _summary(split_rows),
            "splits": split_rows,
        }
    return {
        "schema": "institutional-lab/regime-deprivation-held-seed-sign-transfer/v1",
        "scope": [
            "Retrospective use of one already-inspected synthetic panel. No worlds, seed search, "
            "weight fitting, independent holdout panel, population inference or causal effect of rulers.",
            "Each split holds out all six placements for one seed in each ecology. Source contrast "
            "uses averages over the remaining 3+3 seed blocks; evaluation uses held 1+1. The two "
            "ecologies each have weight 1/2 in each affine contrast.",
            "The score is q times the death-specific contrast plus (1-q) times the streak contrast. "
            "Each endpoint compares neo-monarchy minus comparator origin in exit-on minus exit-off change; "
            "negative is lower relative harm change, not necessarily a favorable absolute level.",
            "Strict opposition means nonzero opposite signs. A tie in either set is not strict agreement "
            "or opposition. Points are listed separately from open spans; points have zero weight-domain length.",
            "Lengths and their arithmetic mean describe geometry on [0,1], not a probability distribution "
            "for q or a statistic from independent splits. All 16 splits reuse the same already-observed blocks.",
        ],
        "comparison_orientation": "Neo-monarchy minus other origin, in exit-on minus exit-off change",
        "q": "weight on death rather than two-adjacent-tick zero-intake streak",
        "denominators": {"founders_per_origin_per_seed_block": 60, "fit_per_origin_per_ecology": 180,
                         "held_per_origin_per_ecology": 60},
        "comparisons": comparisons,
        "empirical_evidence": False,
    }


def replay(path=SOURCE):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("pinned founder deprivation report SHA256 mismatch")
    return {"source": {"path": SOURCE_RELPATH, "sha256": SOURCE_SHA256, "bytes": len(raw)},
            **build(json.loads(raw))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=SOURCE)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.dumps(replay(args.input), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(data, end="")
    else:
        for source in (args.input, SOURCE):
            same = (args.output.resolve() == source.resolve()
                    or (args.output.exists() and args.output.samefile(source)))
            if same:
                raise ValueError("output must not overwrite retained source")
        args.output.write_text(data, encoding="utf-8")


if __name__ == "__main__":
    main()
