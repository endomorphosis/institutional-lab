"""Sharp interior survival bounds without specifying an annual hazard."""

from fractions import Fraction
import json

from .benchmark import AGES, SURVIVORS

ADDITIONAL_AGES = (25, 35, 45, 55, 65, 75, 85)
# The intervening Kvarlevande values from the same Statistics Sweden scan.
ADDITIONAL = {
    "1751–1790": {"male": (5403, 4786, 4100, 3245, 2222, 1003, 181),
                  "female": (5717, 5140, 4484, 3747, 2729, 1310, 253)},
    "1791–1815": {"male": (5719, 5134, 4430, 3483, 2280, 945, 107),
                  "female": (6064, 5504, 4817, 3997, 2803, 1265, 170)},
}
WINDOWS = ((40, 42), (40, 47), (60, 62), (60, 67), (80, 82), (80, 87))


def bounds(survivors, start, end):
    """No interpolation; start must be observed and end must be bracketed."""
    if start not in survivors or end <= start or end > max(survivors):
        raise ValueError("need anchor at entry and later target within observed ages")
    anchors = sorted(survivors.items())
    if any(v < 0 for _, v in anchors) or any(y > x for (_, x), (_, y) in zip(anchors, anchors[1:])):
        raise ValueError("life-table survival counts must be nonnegative and nonincreasing")
    denominator = survivors[start]
    if denominator == 0:
        raise ValueError("undefined survival after empty entry")
    a = max(t for t in survivors if t <= end)
    b = min(t for t in survivors if t >= end)
    return Fraction(survivors[b], denominator), Fraction(survivors[a], denominator)


def evaluate():
    results = {}
    for period, strata in SURVIVORS.items():
        results[period] = {}
        for stratum, values in strata.items():
            coarse = dict(zip(AGES, values, strict=True))
            fine = coarse | dict(zip(ADDITIONAL_AGES, ADDITIONAL[period][stratum], strict=True))
            results[period][stratum] = []
            for start, end in WINDOWS:
                cl, cu = bounds(coarse, start, end)
                fl, fu = bounds(fine, start, end)
                assert cl <= fl <= fu <= cu
                results[period][stratum].append(dict(
                    from_age=start, to_age=end,
                    ten_year=[str(cl), str(cu)], five_year=[str(fl), str(fu)]))
    return dict(scope="same-stratum survival from a known age; monotonicity only", results=results)


if __name__ == "__main__":
    print(json.dumps(evaluate(), ensure_ascii=False, indent=2, sort_keys=True))
