"""Single hypothetical death vacancy; calendar-age survival sensitivity only."""

from fractions import Fraction
import json

from .benchmark import AGES, SURVIVORS
from .timing import ADDITIONAL, ADDITIONAL_AGES, bounds


def completion(anchors, early):
    """Place each band's deaths at its first or last integer annual boundary."""
    if not anchors or min(anchors.values()) < 0:
        raise ValueError("need nonnegative anchor survivor counts")
    remaining = dict(anchors)
    bands = tuple(zip(sorted(anchors), sorted(anchors)[1:]))
    if any(anchors[a] < anchors[b] for a, b in bands) or not early <= set(bands):
        raise ValueError("invalid survival anchors or unknown early band")
    for a, b in bands:
        remaining.update({y: anchors[b] if (a, b) in early else anchors[a]
                          for y in range(a + 1, b)})
    return remaining


def comparison(anchors, child_age, rotation_age, years):
    if years <= 0 or child_age >= rotation_age:
        raise ValueError("require a positive common horizon and strictly younger child")
    child_target, rotation_target = child_age + years, rotation_age + years
    c_lo, c_hi = bounds(anchors, child_age, child_target)
    r_lo, r_hi = bounds(anchors, rotation_age, rotation_target)

    def band(target):
        if target in anchors:
            return set()
        return {(max(a for a in anchors if a < target), min(a for a in anchors if a > target))}

    child_band, rotation_band = band(child_target), band(rotation_target)
    if child_band & rotation_band:
        raise ValueError("target ages share a band; marginal corners may be infeasible")
    records = {}
    for key, early, expected in (("minimum", child_band, c_lo - r_hi),
                                 ("maximum", rotation_band, c_hi - r_lo)):
        curve = completion(anchors, early)
        c = Fraction(curve[child_target], anchors[child_age])
        r = Fraction(curve[rotation_target], anchors[rotation_age])
        assert c - r == expected and all(curve[a] == n for a, n in anchors.items())
        records[key] = dict(early_bands=[list(band) for band in sorted(early)], child=str(c), rotation=str(r),
                            child_minus_rotation=str(c - r))
    sign = ("strict_reversal_possible" if c_lo - r_hi < 0 < c_hi - r_lo else
            "child_strictly_higher" if c_lo > r_hi else
            "rotation_strictly_higher" if r_lo > c_hi else "weak_or_tied")
    return dict(years=years, sign=sign, witnesses=records)


def evaluate():
    result = {}
    for period, strata in SURVIVORS.items():
        result[period] = {}
        for stratum, values in strata.items():
            anchors = dict(zip(AGES, values, strict=True)) | dict(
                zip(ADDITIONAL_AGES, ADDITIONAL[period][stratum], strict=True))
            result[period][stratum] = [comparison(anchors, 55, 60, t) for t in (2, 5, 7, 10)]
    return dict(appointment_ages={"child": 55, "rotation": 60},
                scope="constructed vacancy, same resident mortality curve for both nominees",
                political_loss=False, migration=False, results=result)


if __name__ == "__main__":
    print(json.dumps(evaluate(), ensure_ascii=False, indent=2, sort_keys=True))
