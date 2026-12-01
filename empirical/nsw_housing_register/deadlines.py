"""Sharp retrospective deadline counts conditional on placement and reported medians."""

from collections import Counter
from fractions import Fraction as F
import json

from empirical.nsw_housing_register import replay

AUDIT_HTML = "https://www.audit.nsw.gov.au/our-work/reports/social-housing"
DEADLINES = (6, 12, 24)


def deadline_extremes(n, median, deadline):
    """Return attaining histograms for the standard sample-median convention."""
    if type(n) is not int or n <= 0 or median < 0 or deadline < 0:
        raise ValueError("expected positive roster and nonnegative waits/deadline")
    k = n // 2
    late = deadline + 1
    if deadline < median:
        low = [(median, n)]
        high = [(0, k), (median if n % 2 else 2 * median, n - k)]
    else:
        high = [(median, n)]
        if n % 2:
            low = [(median, k + 1), (late, k)]
        elif deadline < 2 * median:
            low = [(0, k), (2 * median, k)]
        else:
            low = [(0, k), (2 * median, 1), (late, k - 1)]

    def compact(groups):
        counts = Counter()
        for wait, count in groups:
            if count:
                counts[wait] += count
        return tuple(sorted(counts.items()))

    return compact(low), compact(high)


def by_deadline(hist, deadline):
    return sum(n for wait, n in hist if wait <= deadline)


def midpair(hist):
    """Read central order statistics without expanding a witness roster."""
    total = sum(n for _, n in hist)
    values = []
    for k in ((total - 1) // 2, total // 2):
        for duration, count in hist:
            if k < count:
                values.append(duration)
                break
            k -= count
    return values


def report():
    src = replay.report()
    placed = {k: v["new_tenancies"] for k, v in src["bridge_by_category"].items()}
    medians = {k: F(v) for k, v in src["published_median_wait_among_new_tenancies_months"].items()}
    total = sum(placed.values())
    points = {}
    for t in DEADLINES:
        groups = {}
        for k, n in placed.items():
            m = medians[k]
            histograms = deadline_extremes(n, m, t)
            for hist in histograms:
                if sum(c for _, c in hist) != n or sum(midpair(hist)) != 2 * m:
                    raise ArithmeticError("median witness does not match the reported cohort")
            bounds = [by_deadline(hist, t) for hist in histograms]
            # A generic 50/50 median doesn't specify the even-sample average.
            generic = [0, n // 2] if t < m else [n - n // 2, n]
            groups[k] = {
                "conditional_count_bounds": bounds,
                "generic_median_count_bounds": generic,
                "attaining_wait_months_and_counts": histograms,
            }
        pooled = [sum(v["conditional_count_bounds"][i] for v in groups.values()) for i in (0, 1)]
        points[t] = {"groups": groups, "pooled_conditional_count_bounds": pooled,
                     "pooled_conditional_share_bounds": [F(x, total) for x in pooled]}
    return {
        "schema": "institutional-lab/nsw-placement-deadlines/v1",
        "source": AUDIT_HTML, "financial_year": "2023–24",
        "unit": "newly housed households only; not an applicant-cohort placement rate",
        "housed": placed, "reported_median_months": medians, "total_housed": total,
        "assumption": "nonnegative real waits; printed medians treated as exact sample medians",
        "deadlines_months": points,
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=2, sort_keys=True))
