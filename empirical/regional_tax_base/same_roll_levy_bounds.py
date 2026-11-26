"""Partial identification of an old-rate bill from a single combined roll total."""

import json
from fractions import Fraction as F

COUNTY = "https://multco.us/file/"
ORDINANCE = "https://www.portland.gov/council/documents/ordinance/passed/192196"


def _exact(value):
    if isinstance(value, bool) or not isinstance(value, (int, str, F)):
        raise TypeError("use exact integer, fractional or decimal-string inputs")
    return F(value)


def bounds(old_rate, new_rate, extended, imposed, rival_floor=0):
    """Old-rate and incremental City assessment intervals on a frozen roll.

    All rates share a common unit, with 0 < old_rate <= new_rate. Each parcel's
    non-City local-option claims divided by the City's rate base must be at
    least rival_floor. Zero requires no positive-coverage assumption.
    """
    a, b, gross, kept, floor = map(_exact, (old_rate, new_rate, extended, imposed, rival_floor))
    if not (0 < a <= b and 0 <= kept <= gross and floor >= 0):
        raise ValueError("invalid rates, bill totals or rival floor")
    q = a / b
    k = (b + floor) / (a + floor)
    old_min, old_max = q * kept, q * min(gross, k * kept)
    return {
        "old_rate_imposed": (old_min, old_max),
        "city_assessment_increase": (kept - old_max, kept - old_min),
    }


def city_imposed(rate, rated_base, other_rate, headroom):
    """One parcel, before rounding. E.g. rated_base = assessed value / 1000."""
    a, v, r, h = map(_exact, (rate, rated_base, other_rate, headroom))
    if min(a, v, r, h) < 0 or a == 0:
        raise ValueError("positive City rate and nonnegative parcel inputs required")
    gross = a * v
    return min(gross, h * a / (a + r))


def witnesses(old_rate, new_rate, extended, imposed, rival_floor=0):
    """Attain the two bounds in a model population with freely allocated bases."""
    a, b, gross, kept, r = map(_exact, (old_rate, new_rate, extended, imposed, rival_floor))
    bounds(a, b, gross, kept, r)

    def row(base, room):
        return {
            "rated_base": base,
            "room": room,
            "other_rate": r,
            "new_extended": b * base,
            "new_imposed": city_imposed(b, base, r, room),
            "old_imposed": city_imposed(a, base, r, room),
        }

    def headroom_for_new(city_kept):
        return city_kept * (b + r) / b

    return {
        "min_old_bills": [row(kept / b, headroom_for_new(kept)), row((gross - kept) / b, 0)],
        "max_old_bills": [row(gross / b, headroom_for_new(kept))],
    }


def report():
    # Row 130L, City of Portland local options within Multnomah County only.
    old = {
        "year": "2025–26",
        "source": COUNTY + "2025-2026-summary-of-assessments-and-taxes/download#page=1",
        "assessed_value": 86_199_124_160,
        "rate_per_thousand": "1.2026",
        "extended": "103663068.34",
        "measure_5_compression": "28306362.14",
        "imposed": "75356706.20",
    }
    current = {
        "year": "2026–27",
        "source": COUNTY + "2026-2027-summary-of-assessments-and-taxes/download#page=1",
        "assessed_value": 88_148_325_770,
        "rate_per_thousand": "1.8026",
        "extended": "158896203.56",
        "measure_5_compression": "49277532.46",
        "imposed": "109618671.10",
    }
    a, b, gross, kept = map(F, (old["rate_per_thousand"], current["rate_per_thousand"],
                               current["extended"], current["imposed"]))
    av_gross = b * current["assessed_value"] / 1000
    return {
        "scope": "Multnomah County City of Portland row 130L; imposed City local-option taxes, not collections or net receipts.",
        "authorization": {"source": ORDINANCE, "parks_rate_per_thousand": "1.4000",
                          "children_rate_per_thousand": "0.4026"},
        "published_roll_rows": [old, current],
        "observed_imposed_difference_not_a_rate_effect": kept - F(old["imposed"]),
        "frozen_current_roll_rate_only_bounds": bounds(a, b, gross, kept),
        "synthetic_endpoint_populations_not_parcel_estimates": witnesses(a, b, gross, kept),
        "assessed_value_normalization_sensitivity": {
            "rate_times_reported_av": av_gross,
            "published_extended_less_rate_times_av": gross - av_gross,
            "bounds_using_rate_times_av": bounds(a, b, av_gross, kept),
        },
        "illustrative_uniform_rival_floor_not_established": {
            "floor_per_thousand": "0.1460",
            **bounds(a, b, gross, kept, "0.1460"),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
