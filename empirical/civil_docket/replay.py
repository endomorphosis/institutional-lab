"""Contrast completed-case speed with the aged share of the open docket."""
from collections import Counter
from itertools import combinations
import json
from pathlib import Path
import re

from .extract import CIRCUITS, SIZES, URL, YEARS

HERE = Path(__file__).resolve().parent
M = "termination_median_months_x10"
A = "pending_over_3y_pct_x10"
N = "pending_over_3y_count"
ORDERS = ("both_lower", "both_higher", "median_lower_aged_share_higher",
          "median_higher_aged_share_lower", "tie_on_at_least_one", "unreported")


def compare(before, after):
    if any(row[k] is None for row in (before, after) for k in (M, A)):
        return "unreported", False
    m, a = (after[k] - before[k] for k in (M, A))
    if m == 0 or a == 0:
        return "tie_on_at_least_one", False
    if (m < 0) == (a < 0):
        return ("both_lower" if m < 0 else "both_higher"), False
    # If each displayed value is within half a unit of its latent value,
    # a gap of at least two units preserves the strict ordering.
    return ("median_lower_aged_share_higher" if m < 0 else "median_higher_aged_share_lower",
            min(abs(m), abs(a)) >= 2)


def unordered_pairs(pairs):
    classes = Counter()
    for a, b in pairs:
        label, separated = compare(a, b)
        if label in ORDERS[:2]:
            classes["agree"] += 1
        elif label in ORDERS[2:4]:
            classes["opposite"] += 1
            classes["opposite_robust_to_half_unit_each"] += separated
        else:
            classes[label] += 1
    return {k: classes[k] for k in ("agree", "opposite", "opposite_robust_to_half_unit_each",
                                   "tie_on_at_least_one", "unreported")}


def validated(periods):
    if set(periods) != {str(y) for y in YEARS}:
        raise ValueError("unexpected reporting periods")
    out = []
    for y in YEARS:
        p = periods[str(y)]
        if p["url"] != URL.format(y) or not re.fullmatch(r"[0-9a-f]{64}", p["sha256"]):
            raise ValueError("unexpected source URL or digest")
        d = p["districts"]
        circuit_count = Counter(r["circuit"] for r in d.values())
        if dict(circuit_count) != dict(zip(CIRCUITS, SIZES, strict=True)):
            raise ValueError("unexpected district frame")
        for row in d.values():
            if set(row) != {M, A, N, "circuit"} or any(
                row[k] is not None and (
                    type(row[k]) is not int or row[k] < 0 or (k == A and row[k] > 1000))
                for k in (M, A, N)
            ):
                raise ValueError("invalid measure")
        out.append(d)
    if {k: r["circuit"] for k, r in out[0].items()} != {k: r["circuit"] for k, r in out[1].items()}:
        raise ValueError("district keys or circuit assignments differ across periods")
    return out


def build(periods):
    a, b = validated(periods)
    within = {}
    for y, d in zip(YEARS, (a, b), strict=True):
        within[str(y)] = {
            "all_pairs": unordered_pairs(combinations(d.values(), 2)),
            "within_circuit_only": unordered_pairs(
                (u, v) for u, v in combinations(d.values(), 2) if u["circuit"] == v["circuit"]),
        }
    changes = {k: [] for k in ORDERS}
    robust = []
    for district in sorted(a):
        label, separated = compare(a[district], b[district])
        changes[label].append(district)
        if separated:
            robust.append(district)
    return {
        "schema": "institutional-lab/civil-docket-stock-flow/v1",
        "periods_end": [f"{y}-06-30" for y in YEARS],
        "sources": {y: {k: p[k] for k in ("url", "sha256")} for y, p in periods.items()},
        "districts_in_each_period": len(a),
        "cross_sectional_order_comparisons": within,
        "district_time_comparisons": changes,
        "district_time_opposite_robust_to_half_unit_each": robust,
        "empirical_scope": "published federal district statistics; no causal regime interpretation",
    }


def main():
    print(json.dumps(build(json.loads((HERE / "observations.json").read_text())),
                     indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
