"""Build the frozen 2025 ACS bilateral forecast packet without opening a target."""
from __future__ import annotations

import argparse
from fractions import Fraction
from hashlib import sha256
import json

from validation.acs_bilateral_brier.assay import off_diagonal, paired_bounds
from validation.acs_bilateral_origin_balance import assay as balanced
from validation.acs_bilateral_transfer import assay as transfer

SCALE = 15 * transfer.SCALE
TRIPLE_SHA256 = "3e4c5e2ff17735f3ab03038d03c480d4d68e942263249f51e6d30291fa7a3f8b"
COMPARISONS = (
    ("blend", "persistence"),  # primary under both weightings
    ("blend", "pooled"),       # secondary
    ("persistence", "pooled"), # replay/control diagnostic
)


def canonical(value):
    return json.dumps(value, separators=(",", ":")).encode("ascii")


def combine(p, q):
    if p.keys() != q.keys():
        raise ValueError("blend inputs have different supports")
    return {
        "persistence": {ij: 15 * x for ij, x in p.items()},
        "pooled": {ij: 15 * x for ij, x in q.items()},
        "blend": {ij: 14 * x + q[ij] for ij, x in p.items()},
    }


def frozen_rows():
    training = (transfer.ROOT / "routes_2023.csv").read_bytes()
    if sha256(training).hexdigest() != transfer.TRAINING_SHA256:
        raise ValueError("training export differs from the frozen 2023 source")
    p, q = transfer.predictions(training)
    order = sorted(p)
    pair = [[i, j, p[i, j], q[i, j]] for i, j in order]
    if sha256(canonical(pair)).hexdigest() != balanced.PREDICTION_SHA256:
        raise ArithmeticError("training replay differs from the pinned baseline pair")
    forecasts = combine(p, q)
    triple = [[i, j, *(forecasts[k][i, j] for k in ("persistence", "pooled", "blend"))]
              for i, j in order]
    if sha256(canonical(triple)).hexdigest() != TRIPLE_SHA256:
        raise ArithmeticError("training replay differs from the frozen forecast triple")
    return triple


def verdict(bounds):
    lo, hi = bounds
    if hi < 0:
        return "first_strictly_better"
    if lo > 0:
        return "second_strictly_better"
    if lo == hi == 0:
        return "exact_tie"
    return "no_strict_winner_across_all_completions"


def score_frame(grid, out, inc, forecasts, scale):
    """Score an already reconciled frame. This does not admit target provenance."""
    if not out or any(n <= 0 for n in out.values()):
        raise ValueError("equal-origin estimand needs positive mover mass at every origin")
    known, suppressed, supply, demand = off_diagonal(grid, out, inc)
    total = sum(out.values())
    equal = dict.fromkeys(out, Fraction(1, len(out)))
    result = {}

    def serialize(bounds):
        return {"lo_hi": [str(v) for v in bounds], "verdict": verdict(bounds)}

    for first, second in COMPARISONS:
        a, b = forecasts[first], forecasts[second]
        # The pooled path also validates full off-diagonal probability vectors.
        pooled = paired_bounds(grid, out, inc, a, b, scale)
        offsets, costs = balanced.score_terms(known, suppressed, out, a, b, scale)

        def solve(weights):
            return balanced.solve(supply, demand, offsets, costs, out, weights, scale)

        if solve({i: Fraction(n, total) for i, n in out.items()}) != pooled:
            raise ArithmeticError("pooled evaluators disagree")
        joint = solve(equal)
        per_origin = {i: solve({i: 1}) for i in sorted(out)}
        outer = tuple(sum(r[k] for r in per_origin.values()) / len(out) for k in (0, 1))
        if not (outer[0] <= joint[0] <= joint[1] <= outer[1]):
            raise ArithmeticError("equal-origin joint bounds escape marginal outer bounds")
        result[f"{first}_minus_{second}"] = {
            "mover_pooled": serialize(pooled),
            "equal_origin_joint": serialize(joint),
            "per_origin_diagnostic": {i: serialize(v) for i, v in per_origin.items()},
        }
    return result


def packet():
    rows = frozen_rows()
    return {
        "schema": "institutional-lab/acs-bilateral-2025-freeze/v1",
        "status": "frozen_not_scored",
        "training_year": 2023,
        "tuning_year": 2024,
        "bilateral_holdout_year": 2025,
        "2025_point_margins_previously_seen": True,
        "training_route_sha256": transfer.TRAINING_SHA256,
        "baseline_pair_sha256": balanced.PREDICTION_SHA256,
        "forecast_triple_sha256": TRIPLE_SHA256,
        "forecast_scale": SCALE,
        "forecast_columns": ["origin_fips", "destination_fips", "persistence", "pooled", "blend"],
        "origin_count": len({row[0] for row in rows}),
        "destination_cells_per_method": len(rows),
        "blend_weights_on_persistence_pooled": ["14/15", "1/15"],
        "primary_contrast": "blend_minus_persistence",
        "secondary_contrast": "blend_minus_pooled",
        "control_contrast": "persistence_minus_pooled",
        "aggregate_weights": ["mover_pooled", "equal_origin_joint"],
        "all_origins_secondary_diagnostic": True,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", action="store_true", help="emit canonical forecast bytes without a newline")
    args = parser.parse_args()
    if args.rows:
        import sys
        sys.stdout.buffer.write(canonical(frozen_rows()))
    else:
        print(json.dumps(packet(), sort_keys=True, separators=(",", ":")))
