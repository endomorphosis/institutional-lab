"""Exact common ecology weights for the retained capacity-and-exit outcomes."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

SOURCE = Path(__file__).with_name("execution_score.json")
SOURCE_SHA256 = "e8ad4d01a47a057669e4786649addd7894bced6b23c3965f38387598bbee9691"
ECOLOGIES = ("abundant", "constrained")
COMPARATORS = ("resident_vote", "hereditary")
ENDPOINTS = ("founder_meal_units", "founder_survivors", "distinct_founder_movers")
CAPS = (32, 36)
FOCAL = "neo_monarchy"


def _mix(pair, weight):
    return pair[0] + weight * (pair[1] - pair[0])


def _regions(pairs):
    """Partition [0, 1] into singleton knots and open intervals."""
    knots = {Fraction(0), Fraction(1)}
    for a, c in pairs.values():
        if a != c and 0 < (root := a / (a - c)) < 1:
            knots.add(root)
    knots = sorted(knots)

    def region(lo, hi):
        w = (lo + hi) / 2
        values = {key: _mix(pair, w) for key, pair in pairs.items()}
        return {
            "kind": "point" if lo == hi else "open_interval",
            "bounds": [str(lo), str(hi)],
            "positive": [k for k, v in values.items() if v > 0],
            "zero": [k for k, v in values.items() if v == 0],
            "negative": [k for k, v in values.items() if v < 0],
            "all_strictly_positive": all(v > 0 for v in values.values()),
            "all_weakly_nonnegative": all(v >= 0 for v in values.values()),
        }

    regions = []
    for i, knot in enumerate(knots):
        if i:
            regions.append(region(knots[i - 1], knot))
        regions.append(region(knot, knot))
    return regions


def replay(source=SOURCE):
    raw = source.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("execution score SHA256 mismatch")
    score = json.loads(raw)
    groups = score["frozen_score"]["by_ecology"]
    if (score["schema"] != "institutional-lab/shared-capacity-exit-execution-score/v1"
            or set(groups) != set(ECOLOGIES)):
        raise ValueError("unexpected execution score support")

    rates = {}
    for ecology, block in groups.items():
        den = block["opening_founders_per_origin_per_capacity_exit_arm"]
        arms = block["absolute_arms"]
        arm_keys = [(row["group_capacity"], row["exit_enabled"]) for row in arms]
        if den != 240 or len(arms) != 4 or set(arm_keys) != {
            (cap, gate) for cap in CAPS for gate in (False, True)
        }:
            raise ValueError("unexpected founder denominator or arms")
        rates[ecology] = {key: {
            regime: {endpoint: Fraction(totals[endpoint], den) for endpoint in ENDPOINTS}
            for regime, totals in row["founder_totals_by_opening_regime"].items()
        } for key, row in zip(arm_keys, arms, strict=True)}

    def relative(ecology, cap, comparator, endpoint):
        off, on = (rates[ecology][cap, gate] for gate in (False, True))
        return (on[FOCAL][endpoint] - off[FOCAL][endpoint]
                - on[comparator][endpoint] + off[comparator][endpoint])

    pairs, primary_levels = {}, {}
    for comp in COMPARATORS:
        for endpoint in ENDPOINTS:
            narrow, wide = [tuple(relative(e, cap, comp, endpoint) for e in ECOLOGIES)
                            for cap in CAPS]
            pairs[f"{comp}/{endpoint}"] = tuple(b - a for a, b in zip(narrow, wide, strict=True))
            if endpoint == ENDPOINTS[0]:
                primary_levels[comp] = {str(cap): list(map(str, pair))
                                        for cap, pair in zip(CAPS, (narrow, wide), strict=True)}
    focal_change = [rates[e][36, True][FOCAL][ENDPOINTS[0]]
                    - rates[e][32, True][FOCAL][ENDPOINTS[0]] for e in ECOLOGIES]
    return {
        "schema": "institutional-lab/shared-capacity-exit-ecology-mix/v1",
        "source_sha256": SOURCE_SHA256,
        "pair_order": list(ECOLOGIES),
        "weight": "one common constrained-ecology share used in every arm and comparator",
        "moderation_by_endpoint_and_comparator": {k: list(map(str, vs)) for k, vs in pairs.items()},
        "primary_relative_exit_effect_per_cap": primary_levels,
        "primary_neo_exit_on_wide_minus_narrow": list(map(str, focal_change)),
        "regions": _regions(pairs),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new path (never overwritten)")
    output = parser.parse_args().output
    payload = json.dumps(replay(), indent=2, sort_keys=True) + "\n"
    if output is None:
        print(payload, end="")
    else:
        with output.open("x") as handle:
            handle.write(payload)


if __name__ == "__main__":
    main()
