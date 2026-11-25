"""Replay the published Table VI timing contrasts, without election microdata."""

from fractions import Fraction as F
import json
from math import sqrt


# Published Table VI probability units, column-specific order matching weights().
COLUMNS = {
    "full": dict(n=373, b=(-59, 7, 229, -118), se=(91, 38, 99, 45)),
    "at_most_five": dict(n=362, b=(-33, -18, 271, -157), se=(96, 44, 104, 67)),
}
COEFFICIENT_HALF_UNIT = F(1, 2000)
# Prose anchors: column, detected violations, AM stations, contrast, rounding
# half-unit of that prose contrast, F statistic, and residual degrees of freedom.
ANCHORS = (
    ("full", 0, 1, F("0.17"), F("0.005"), F("2.89"), 324),
    ("full", 3, 1, F("-0.161"), F("0.0005"), F("2.81"), 324),
    ("at_most_five", 3, 1, F("-0.29"), F("0.005"), F("4.02"), 314),
)


def weights(v, r):
    """The terms multiplied by the indicator for reporting before the election."""
    if v < 0 or r < 0:
        raise ValueError("Counts must be nonnegative")
    return 1, v, r, v * r


def linear(weights_, coefficients):
    return sum(w * x for w, x in zip(weights_, coefficients, strict=True))


def point_and_rounding(w, b):
    point = linear(w, tuple(F(x, 1000) for x in b))
    radius = sum(map(abs, w)) * COEFFICIENT_HALF_UNIT
    return point, (point - radius, point + radius)


def se_bounds_from_diagonal(w, se):
    """Bounds across arbitrary PSD covariances and the printed SE rounding."""
    ranges = [(abs(x) * (F(s, 1000) - COEFFICIENT_HALF_UNIT),
               abs(x) * (F(s, 1000) + COEFFICIENT_HALF_UNIT))
              for x, s in zip(w, se, strict=True)]
    hi = sum(b for _, b in ranges)
    low = max([F(0)] + [a - (hi - b) for a, b in ranges])
    return low, hi


def anchored_se(column, v, r, estimate, half, statistic, df):
    _, (lo, hi) = point_and_rounding(weights(v, r), COLUMNS[column]["b"])
    lo, hi = max(lo, estimate - half), min(hi, estimate + half)
    fhalf = F(1, 200)
    if lo > hi or statistic <= fhalf or lo * hi <= 0:
        raise ValueError("Inconsistent or uninformative printed anchor")
    smaller, larger = sorted((abs(lo), abs(hi)))
    bounds = float(smaller) / sqrt(statistic + fhalf), float(larger) / sqrt(statistic - fhalf)
    return {
        "sample": column, "reported_violations": v, "am_stations": r,
        "author_approx_effect": estimate, "f_1_df": statistic, "residual_df": df,
        "point_interval_reconciling_table_and_prose": (lo, hi),
        "se_approx_from_prose_and_f": float(abs(estimate)) / sqrt(statistic),
        "se_bounds_allowing_rounding": bounds,
    }


def combined_gradient(anchors):
    """Bound the difference without inventing covariance between two contrasts."""
    clean, three = anchors[:2]
    b0, b3 = clean["se_bounds_allowing_rounding"], three["se_bounds_allowing_rounding"]
    se_diag = se_bounds_from_diagonal((0, 3, 0, 3), COLUMNS["full"]["se"])
    lo_se = max(float(se_diag[0]), b0[0] - b3[1], b3[0] - b0[1], 0)
    hi_se = min(float(se_diag[1]), b0[1] + b3[1])
    l0, u0 = clean["point_interval_reconciling_table_and_prose"]
    l3, u3 = three["point_interval_reconciling_table_and_prose"]
    point_range = l3 - u0, u3 - l0
    return {"difference": "three minus zero detected violations at one AM station, full sample",
            "point_range_allowing_print_rounding": point_range, "paired_se_bounds": (lo_se, hi_se),
            "outer_normal_95_envelope_not_an_estimated_ci": (
                float(point_range[0]) - 1.96 * hi_se, float(point_range[1]) + 1.96 * hi_se)}


def report():
    anchors = [anchored_se(*row) for row in ANCHORS]
    panels = {}
    for name, sample in COLUMNS.items():
        panel = []
        for r in (0, 1):
            for v in range(4):
                w = weights(v, r)
                point, (lo, hi) = point_and_rounding(w, sample["b"])
                panel.append({"am_stations": r, "reported_violations": v, "point": point,
                              "printed_coefficient_rounding": (lo, hi),
                              "se_bounds_from_marginals": se_bounds_from_diagonal(w, sample["se"]),
                              "penalties_only_minimum_point_gap": max(0, lo)})
        panels[name] = {"n": sample["n"], "effects": panel}
    return {"scope": "printed estimates, not microdata, media assignment or true misconduct",
            "doi": "10.1162/qjec.2008.123.2.703", "source": "Table VI columns (1)-(2) and prose",
            "unit": "probability difference", "panels": panels,
            "prose_f_anchors": anchors, "gradient_uncertainty_bound": combined_gradient(anchors)}


def stable(value):
    if isinstance(value, F):
        return str(value)
    if isinstance(value, float):
        return round(value, 10)
    if isinstance(value, (tuple, list)):
        return [stable(v) for v in value]
    if isinstance(value, dict):
        return {k: stable(v) for k, v in value.items()}
    return value


if __name__ == "__main__":
    print(json.dumps(stable(report()), indent=2, sort_keys=True, allow_nan=False))
