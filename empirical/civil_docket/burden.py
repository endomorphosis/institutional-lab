"""Bound civil docket sizes by inverting paired published counts and percentages."""
from fractions import Fraction
import json

from .replay import A, CIRCUITS, HERE, N, YEARS, validated


def docket_bounds(aged, pct_x10):
    """Sharp integer size interval under closed half-unit rounding bands.

    This assay requires a positive count and a strictly positive lower
    percentage endpoint in every row; it does not impute zero/missing rows.
    """
    if (type(aged) is not int or type(pct_x10) is not int
            or aged <= 0 or not 1 <= pct_x10 <= 1000):
        raise ValueError("requires positive reported count and percentage")
    up = 2 * pct_x10 + 1
    lo = max(aged, (2000 * aged + up - 1) // up)
    hi = 2000 * aged // (2 * pct_x10 - 1)
    if lo > hi:
        raise ValueError("no integer docket consistent with the published band")
    return lo, hi


def summarize(rows):
    aged = lo = hi = pct_sum = 0
    for r in rows:
        low, high = docket_bounds(r[N], r[A])
        aged += r[N]
        lo += low
        hi += high
        pct_sum += r[A]
    return {
        "districts": len(rows),
        "aged_count": aged,
        "eligible_pending_bounds": [lo, hi],
        "aged_share": [Fraction(aged, hi), Fraction(aged, lo)],
        "mean_displayed_district_share": Fraction(pct_sum, 1000 * len(rows)),
    }


def direction(lo, hi):
    if lo > 0:
        return "increase"
    if hi < 0:
        return "decrease"
    return "tie" if lo == hi == 0 else "not_strictly_ordered"


def build(periods):
    first, second = validated(periods)
    groups = ("all_covered_districts", *CIRCUITS)
    levels = {
        str(y): {
            group: summarize([r for r in rows.values() if
                              group == "all_covered_districts" or r["circuit"] == group])
            for group in groups
        }
        for y, rows in zip(YEARS, (first, second), strict=True)
    }
    changes = {}
    for group in groups:
        a, b = (levels[str(y)][group] for y in YEARS)
        dlo = b["aged_share"][0] - a["aged_share"][1]
        dhi = b["aged_share"][1] - a["aged_share"][0]
        dm = b["mean_displayed_district_share"] - a["mean_displayed_district_share"]
        dn = b["aged_count"] - a["aged_count"]
        changes[group] = {
            "aged_count_change": dn,
            "aged_count_direction": direction(dn, dn),
            "aged_share_change": [dlo, dhi],
            "aged_share_direction": direction(dlo, dhi),
            "mean_displayed_district_share_change": dm,
            "mean_displayed_district_share_direction": direction(dm, dm),
        }
    return {
        "schema": "institutional-lab/civil-docket-burden/v1",
        "sources": {y: {k: p[k] for k in ("url", "sha256")} for y, p in periods.items()},
        "scope": "93 covered districts; two pending-stock snapshots; no causal regime interpretation",
        "interval_assumption": "integer district docket sizes, independently constrained by closed half-unit bands",
        "levels": levels,
        "changes": changes,
    }


def render(periods):
    return json.dumps(build(periods), indent=2, sort_keys=True, default=str) + "\n"


if __name__ == "__main__":
    print(render(json.loads((HERE / "observations.json").read_text())), end="")
