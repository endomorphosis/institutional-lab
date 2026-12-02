"""Brier sensitivity to partial scope-specific fitting on frozen OR/WA J2J counts."""

import json
from fractions import Fraction as F

from empirical.j2j_stable_transfer import assay as prior

WINDOWS = {"Q3": (3,), "Q4": (4,), "Q3-Q4": prior.HOLDOUT}


def curve(points):
    """Exact event-average Brier difference from the class-only anchor.

    points are (count, stable count, pooled forecast, scope forecast).
    The difference at scope weight w is w * (slope + w * curvature).
    """
    counts = []
    slopes = []
    curvatures = []
    for n, yes, pooled, local in points:
        delta = local - pooled
        counts.append(n)
        slopes.append(2 * delta * (n * pooled - yes))
        curvatures.append(n * delta * delta)
    n = sum(counts)
    if n <= 0:
        raise ValueError("positive score denominator required")
    slope = sum(slopes, F(0)) / n
    curvature = sum(curvatures, F(0)) / n
    if not curvature and slope:
        raise ArithmeticError("unchanged predictions must have zero slope")
    cutoff = -slope / curvature if curvature else None
    optimum = min(F(1), max(F(0), cutoff / 2)) if cutoff is not None else None
    return {
        "switch_events": n,
        "slope": slope,
        "curvature": curvature,
        "full_scope_minus_pooled_brier": slope + curvature,
        "strict_improvement_positive_weight_possible": slope < 0,
        "break_even_cutoff_before_clipping": cutoff,
        "retrospective_minimizing_scope_weight": optimum,
        "retrospective_minimum_delta": optimum * (slope + optimum * curvature)
        if optimum is not None else F(0),
    }


def joint_window(rows):
    """Positive scope weights improving every row: w <= 1 and w < cap."""
    feasible = all(x["strict_improvement_positive_weight_possible"] for x in rows)
    return {
        "any_common_positive_weight": feasible,
        "strict_cap_before_unit_interval_clipping": min(
            x["break_even_cutoff_before_clipping"] for x in rows) if feasible else None,
    }


def build(report):
    cells = prior.decode(report)
    baseline = prior.build(report)
    results = {}
    for d in prior.DESTINATIONS:
        state = prior.STATES[d]
        results[state] = {}
        for s in prior.SCOPES:
            trained = {}
            for c in prior.CLASSES:
                pooled = prior.rate(prior.pool(cells, prior.TRAIN, d, prior.SCOPES, (c,)))
                scope = prior.rate(prior.pool(cells, prior.TRAIN, d, (s,), (c,)))
                trained[c] = pooled, scope
            windows = {}
            for name, quarters in WINDOWS.items():
                row = curve([(*cells[q, d, s, c], *trained[c])
                             for q in quarters for c in prior.CLASSES])
                previous = baseline["by_destination"][state]["holdout"][name][s]
                if (row["switch_events"] != previous["switch_events"] or
                        row["full_scope_minus_pooled_brier"] != -previous["class_minus_class_scope"]):
                    raise ArithmeticError("Brier endpoint fails to reconcile to prior holdout")
                windows[name] = row
            results[state][s] = {
                "fit": {c: {"pooled": p, "separate_scope": a} for c, (p, a) in trained.items()},
                "score_windows": windows,
                "common_weight_across_quarters": joint_window([windows["Q3"], windows["Q4"]]),
            }
    common = {}
    for s in prior.SCOPES:
        common[s] = joint_window([results[prior.STATES[d]][s]["score_windows"][q]
                                  for d in prior.DESTINATIONS for q in ("Q3", "Q4")])
    return {
        "schema": "institutional-lab/j2j-scope-shrinkage/v1",
        "source_aggregate_sha256": prior.SOURCE_SHA,
        "source_release": report["release"], "year": report["year"],
        "fit_quarters": prior.TRAIN,
        "score_quarters": prior.HOLDOUT,
        "orientation": "score minus pooled anchor; negative improves",
        "weight": "one common scope-specific weight across classes per evaluated group",
        "hindsight": "cutoffs and optima use scored observations, not forward validation of a selected weight",
        "by_destination": results,
        "common_weight_across_destinations_and_quarters": common,
    }


def main():
    print(json.dumps(build(prior.read_source()), default=str, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
