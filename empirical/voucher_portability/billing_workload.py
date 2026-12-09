"""Historical portability workload benchmark and a separate two-bucket sensitivity test."""

from fractions import Fraction
import json
from typing import NamedTuple

from .admin_fee import default_quote

HUD = {
    "url": "https://www.huduser.gov/portal/publications/pdf/AdminFeeStudy_2015.pdf#page=114",
    "edition": "August 2015 final report, section 4.2.3 and Exhibit 4-8",
    "pdf_pages": [113, 114], "printed_pages": [70, 71],
    "filename": "hud-admin-fee-study-2015.pdf", "bytes": 5566670,
    "sha256": "2d2c7b3e97fe9b98fc5075d4430ec98effa75983c9876b0d633a8ecb37d642e9",
}


class Window(NamedTuple):
    """One two-month agency window; missing evidence is represented by None."""
    minutes: int | None
    new_cases: int | None
    billed_unit_months: int | None
    same_window: bool
    closed_work_buckets: bool
    new_minutes_bounds: tuple[int, int] | None = None


def whole(value):
    return type(value) is int and value >= 0


def diagnose(w):
    """Sharp lattice of recurring workload only under a closed two-bucket partition."""
    total, new, billed, matched, closed, bounds = w
    if any(v is not None and not whole(v) for v in (total, new, billed)):
        raise ValueError("counts and total minutes must be nonnegative integers or unknown")
    if type(matched) is not bool or type(closed) is not bool:
        raise ValueError("window and scope attestations must be explicit")
    if bounds is not None and (not isinstance(bounds, tuple) or len(bounds) != 2 or
                               not all(map(whole, bounds)) or bounds[0] > bounds[1]):
        raise ValueError("require ordered inclusive new-work bounds in integer minutes")
    result = {"status": "insufficient_evidence", "two_month_pooled_minutes_per_count": None,
              "attainable_billing_minutes": None, "billing_minutes_per_unit_month_bounds": None}
    if not matched or None in (total, new, billed):
        return result
    pooled = new + Fraction(billed, 2)
    if pooled:
        result["two_month_pooled_minutes_per_count"] = str(total / pooled)
    if not closed:
        result["status"] = "work_scope_not_closed"
        return result
    lo, hi = bounds if bounds is not None else (0, total)
    if hi > total:
        raise ValueError("new-work bound exceeds all accounted minutes")
    if not new:
        if lo != 0:
            raise ValueError("new-work minutes without any new case in this closed model")
        hi = 0
    if not billed:
        if not lo <= total <= hi:
            raise ValueError("billing scope cannot absorb minutes with zero billed months")
        result["status"] = "no_billed_unit_months"
        return result
    lower, upper = total - hi, total - lo
    return result | {"status": "conditional_billing_bounds", "attainable_billing_minutes": [lower, upper],
                     "billing_minutes_per_unit_month_bounds": [str(Fraction(v, billed)) for v in (lower, upper)]}


def source_summary():
    """Published descriptive rows, without treating observations as transportable costs."""
    return {
        "source": HUD,
        "exhibit_4_8": {"agency_count": 50, "rms_weeks": 8,
                        "denominator": "new ports plus average count of existing billed port-ins",
                        "unit": "mixed minutes per port-in count, not per billed unit-month",
                        "minutes": {"min": 4, "p25": 25, "median": 100, "mean": 155,
                                    "p75": 228, "max": 925, "printed_ci_95": [102, 209]}},
        "ongoing_heavy_subset": {"agency_count": 9, "mixed_mean_minutes": 31,
                                  "approx_billing_minutes_per_year_assuming_most_time_recurring": 202,
                                  "avoided_regular_frontline_minutes_per_year": 100,
                                  "approx_incremental_minutes_per_year_vs_own_household": 102,
                                  "not_separately_measured": True},
    }


def report():
    base = Window(310, 1, 2, True, True)
    matched_fee = default_quote(6059, 4205, 12)["rounded_fee_cents"]
    cents_per_minute = 50
    rows = []
    for minutes in (240, 70):
        result = diagnose(base._replace(new_minutes_bounds=(minutes, minutes)))
        recurring = Fraction(result["billing_minutes_per_unit_month_bounds"][0])
        labor = recurring * cents_per_minute
        rows.append({"new_minutes": minutes, "total_minutes": base.minutes,
                     "billing_minutes": base.minutes-minutes, "billed_unit_months": base.billed_unit_months,
                     "mixed_minutes_per_count": result["two_month_pooled_minutes_per_count"],
                     "billing_minutes_per_unit_month": str(recurring),
                     "assumed_billing_labor_cents_per_unit_month": str(labor),
                     "assumed_fee_less_billing_labor_cents_per_unit_month": str(matched_fee-labor)})
    return {"published_descriptive": source_summary(),
            "synthetic_only": {"window": base._asdict(), "full_partition_range": diagnose(base),
                               "externally_bounded_new_work": diagnose(base._replace(new_minutes_bounds=(70, 240))),
                               "incomplete_scope": diagnose(base._replace(closed_work_buckets=False)),
                               "unmatched_windows": diagnose(base._replace(same_window=False)),
                               "no_billed_months": diagnose(base._replace(billed_unit_months=0)),
                               "assumed_cents_per_billing_minute": cents_per_minute,
                               "assumed_full_fee_credit_cents_per_billed_month": matched_fee,
                               "matched_endpoint_witnesses": rows},
            "scope": "no actual unit-month costs, 2026 workload, settlement, behavior, or regime effects"}


def pretty():
    return json.dumps(report(), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(pretty(), end="")
