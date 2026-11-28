"""Audit the fixed ACS forecast pair with equal-origin and single-origin weights."""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from math import lcm

from validation.acs_bilateral_2024 import assay as bilateral
from validation.acs_bilateral_brier.assay import off_diagonal, transport_minimum
from validation.acs_bilateral_transfer import assay as transfer

PREDICTION_SHA256 = "207c661fa4f360708b39c8a35195a9b465223ba48cf4b2277f65d1ba1abd7165"
TRANSFER_REPORT_SHA256 = "d42ff80d5c69a4cc34c66fe1c1dc08eea70a639e614ccd07394c3a765d52d9b4"


def solve(supply, demand, offsets, costs, out, weights, scale):
    """Exact fixed-margin score with rational nonnegative origin weights summing to 1.

    Offsets and costs are the denominator-cleared row totals and per-cell
    linear contrasts; the remaining division by origin count is explicit.
    """
    if (type(scale) is not int or scale < 1 or not weights or not weights.keys() <= out.keys()
            or any(type(w) not in (int, Fraction) or w < 0 for w in weights.values()) or sum(weights.values()) != 1
            or any(out[i] <= 0 for i in weights)):
        raise ValueError("expected normalized weights over positive origin counts")
    multipliers = {i: Fraction(w) / out[i] for i, w in weights.items()}
    denominator = lcm(*(v.denominator for v in multipliers.values()))
    integer = {i: v.numerator * (denominator // v.denominator) for i, v in multipliers.items()}
    offset = sum(integer[i] * offsets[i] for i in integer)
    priced = {(i, j): integer.get(i, 0) * c for (i, j), c in costs.items()}
    low = transport_minimum(supply, demand, priced)
    high = -transport_minimum(supply, demand, {p: -v for p, v in priced.items()})
    return tuple(Fraction(offset + value, denominator * scale ** 2) for value in (low, high))


def score_terms(known, suppressed, out, a, b, scale):
    offsets = dict.fromkeys(out, 0)
    for (i, j), x in a.items():
        offsets[i] += out[i] * (x ** 2 - b[i, j] ** 2)
    for (i, j), count in known.items():
        offsets[i] += 2 * scale * count * (b[i, j] - a[i, j])
    costs = {p: 2 * scale * (b[p] - a[p]) for p in suppressed}
    return offsets, costs


def classify(bounds):
    lo, hi = bounds
    if hi < 0:
        return "persistence"
    if lo > 0:
        return "pooled"
    if lo == hi == 0:
        return "tie"
    return "not_a_strict_uniform_winner"


def build_report():
    training = (transfer.ROOT / "routes_2023.csv").read_bytes()
    previous = (transfer.ROOT / "report.json").read_bytes()
    if (sha256(training).hexdigest() != transfer.TRAINING_SHA256
            or sha256(previous).hexdigest() != TRANSFER_REPORT_SHA256):
        raise ValueError("frozen transfer source hash mismatch")
    a, b = transfer.predictions(training)
    canonical = [[i, j, a[i, j], b[i, j]] for i, j in sorted(a)]
    digest = sha256(json.dumps(canonical, separators=(",", ":")).encode("ascii")).hexdigest()
    if digest != PREDICTION_SHA256:
        raise ValueError("forecast pair differs from the published transfer pair")
    source = bilateral.load_normalized(bilateral.ROOT / "routes.csv")
    grid = bilateral.read_grid(source)
    margins, total = bilateral.published_margins()
    out, inc = ({i: m[k] for i, m in margins.items()} for k in ("outbound", "inbound"))
    known, suppressed, supply, demand = off_diagonal(grid, out, inc)
    offsets, costs = score_terms(known, suppressed, out, a, b, transfer.SCALE)

    def by_weights(weights):
        return solve(supply, demand, offsets, costs, out, weights, transfer.SCALE)

    def serialized(bounds):
        return [str(x) for x in bounds]

    pooled = by_weights({i: Fraction(mass, total) for i, mass in out.items()})
    previous_interval = json.loads(previous)["conditional_pooled_brier_lo_hi"][
        "persistence_minus_pooled"
    ]
    if serialized(pooled) != previous_interval:
        raise ArithmeticError("mover-pooled replay disagrees with frozen transfer")
    balanced = by_weights(dict.fromkeys(out, Fraction(1, len(out))))
    rows = {i: by_weights({i: 1}) for i in sorted(out)}
    # Endpoints of individual intervals may come from different tables.
    outer = tuple(sum(row[k] for row in rows.values()) / len(rows) for k in (0, 1))
    if not (outer[0] <= balanced[0] <= balanced[1] <= outer[1]):
        raise ArithmeticError("joint interval escapes the marginal outer bound")
    return {
        "schema": "institutional-lab/acs-bilateral-origin-balance/v1",
        "contrast": "Brier(persistence) minus Brier(pooled)",
        "target_route_sha256": bilateral.NORMALIZED_SHA256,
        "frozen_forecast_pair_sha256": digest,
        "mover_pooled": serialized(pooled),
        "equal_origin_joint": serialized(balanced),
        "equal_origin_outer_from_individual_intervals": serialized(outer),
        "origin_strict_order_counts": dict(Counter(classify(row) for row in rows.values())),
        "per_origin": {i: {"lo_hi": serialized(bounds), "classification": classify(bounds),
                           "movers": out[i], "suppressed_mass": supply[i]}
                       for i, bounds in rows.items()},
    }


if __name__ == "__main__":
    print(json.dumps(build_report(), sort_keys=True, separators=(",", ":")))
