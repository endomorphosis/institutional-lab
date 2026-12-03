"""Conditional duration envelopes for eight adult CPS-FSS Table S-9 rows."""

import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path

TRANSCRIPTION = Path(__file__).with_name("transcription.json")
TRANSCRIPTION_SHA256 = "5a900f6904b4a24d3e85f824f96d6083064edb43f83d5cd6faf7f756f8fdbea0"
BINS = ((1, 7), (8, 14), (15, 30))
MIDPOINTS = tuple(Fraction(lo + hi, 2) for lo, hi in BINS)
HALF_PP = Fraction(1, 2)
TENTH_PP_HALF = Fraction(1, 20)
HUNDREDTH_PP_HALF = Fraction(1, 200)


def _sum_product(a, b):
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def positive_days_range(bin_percent, radius_pp, lo_days, hi_days):
    """Minimum/maximum mean with bin masses in a box intersected with simplex."""
    if len(bin_percent) != 3 or len(lo_days) != 3 or len(hi_days) != 3:
        raise ValueError("expected three bins and three lower/upper rewards")
    shown = [Fraction(x) for x in bin_percent]
    radius_pp = Fraction(radius_pp)
    if radius_pp < 0 or any(not 0 <= x <= 100 for x in shown):
        raise ValueError("invalid percentage or radius")
    if any(lo > hi for lo, hi in zip(lo_days, hi_days)):
        raise ValueError("invalid rewards")
    lower = [max(Fraction(0), (x - radius_pp) / 100) for x in shown]
    upper = [min(Fraction(1), (x + radius_pp) / 100) for x in shown]
    if sum(lower) > 1 or sum(upper) < 1:
        return None

    def extreme(rewards, reverse):
        masses = lower.copy()
        residual = 1 - sum(lower)
        for i in sorted(range(3), key=rewards.__getitem__, reverse=reverse):
            add = min(residual, upper[i] - lower[i])
            masses[i] += add
            residual -= add
        return _sum_product(masses, rewards)

    return extreme(lo_days, False), extreme(hi_days, True)


def _display_interval(point, radius, floor, ceiling):
    return max(floor, point - radius), min(ceiling, point + radius)


def _intersect(left, right):
    if left is None or right is None:
        return None
    lower, upper = max(left[0], right[0]), min(left[1], right[1])
    return (lower, upper) if lower <= upper else None


def _daily(monthly, days):
    if days is None:
        return None
    return monthly[0] * days[0] / 30, monthly[1] * days[1] / 30


def _compatibility(shares, radius, monthly, shown_mean, shown_daily):
    envelope = positive_days_range(shares, radius, MIDPOINTS, MIDPOINTS)
    common_mean = _intersect(envelope, shown_mean)
    common_daily = _daily(monthly, common_mean)
    return {
        "share_simplex_feasible": envelope is not None,
        "midpoint_mean_days": envelope,
        "midpoint_matches_displayed_mean": common_mean is not None,
        "daily_percent_from_joint_inputs": common_daily,
        "all_displays_jointly_compatible": _intersect(common_daily, shown_daily) is not None,
    }


def summarize_row(row, year):
    """Keep identification envelopes separate from display compatibility checks."""
    monthly_pt, mean_pt, daily_pt = (
        Fraction(row[key]) for key in ("monthly_percent", "mean_days", "daily_percent")
    )
    shares = tuple(Fraction(x) for x in row["bin_percent"])
    monthly = _display_interval(monthly_pt, HUNDREDTH_PP_HALF, 0, 100)
    shown_mean = _display_interval(mean_pt, TENTH_PP_HALF, 1, 30)
    shown_daily = _display_interval(daily_pt, HUNDREDTH_PP_HALF, 0, 100)
    days = positive_days_range(shares, HALF_PP, *(tuple(xs) for xs in zip(*BINS)))
    if days is None:
        raise ValueError("chosen half-point sensitivity gives empty mass simplex")
    monthly_mean_daily = _daily(monthly, shown_mean)
    displayed_bin_midpoint = _sum_product(shares, MIDPOINTS) / 100
    return {
        "displayed": row,
        "displayed_bin_percent_total": sum(shares),
        "monthly_percent_interval": monthly,
        "conditional_days_envelope": days,
        "daily_equivalent_percent_envelope": _daily(monthly, days),
        "display_arithmetic": {
            "monthly_percent_times_displayed_mean_days_over_30": monthly_pt * mean_pt / 30,
            "unnormalized_displayed_bin_midpoint_days": displayed_bin_midpoint,
            "monthly_percent_times_unnormalized_displayed_bin_midpoint_days_over_30":
                monthly_pt * displayed_bin_midpoint / 30,
        },
        "monthly_mean_daily_display_compatibility": {
            "daily_percent_from_monthly_and_mean": monthly_mean_daily,
            "published_daily_percent_interval": shown_daily,
            "compatible": _intersect(monthly_mean_daily, shown_daily) is not None,
        },
        "joint_display_compatibility_half_point":
            _compatibility(shares, HALF_PP, monthly, shown_mean, shown_daily),
        "joint_display_compatibility_literal_bin_precision":
            _compatibility(shares, TENTH_PP_HALF if year == "2023" else HALF_PP,
                           monthly, shown_mean, shown_daily),
    }


def read_transcription(source_dir=None):
    raw = TRANSCRIPTION.read_bytes()
    if hashlib.sha256(raw).hexdigest() != TRANSCRIPTION_SHA256:
        raise ValueError("transcription SHA-256 mismatch")
    result = json.loads(raw)
    if source_dir is not None:
        for source in result["sources"].values():
            data = (Path(source_dir) / source["filename"]).read_bytes()
            if len(data) != source["bytes"] or hashlib.sha256(data).hexdigest() != source["sha256"]:
                raise ValueError(f"source byte count or SHA-256 mismatch: {source['filename']}")
    return result


def _difference(new, old):
    return new[0] - old[1], new[1] - old[0]


def evaluate(source_dir=None):
    data = read_transcription(source_dir)
    results = {}
    for item, rows in data["rows"].items():
        by_year = {year: summarize_row(row, year) for year, row in rows.items()}
        old, new = by_year["2023"], by_year["2024"]
        results[item] = {
            "by_year": by_year,
            "2024_minus_2023": {
                "displayed_monthly_percentage_points":
                    Fraction(rows["2024"]["monthly_percent"]) - Fraction(rows["2023"]["monthly_percent"]),
                "displayed_daily_percentage_points":
                    Fraction(rows["2024"]["daily_percent"]) - Fraction(rows["2023"]["daily_percent"]),
                "monthly_percentage_points":
                    _difference(new["monthly_percent_interval"], old["monthly_percent_interval"]),
                "conditional_days":
                    _difference(new["conditional_days_envelope"], old["conditional_days_envelope"]),
                "daily_equivalent_percentage_points": _difference(
                    new["daily_equivalent_percent_envelope"], old["daily_equivalent_percent_envelope"]),
            },
        }
    return {
        "sources": data["sources"],
        "transcription_sha256": TRANSCRIPTION_SHA256,
        "contract": {
            "scope": ("Four adult household conditions with numeric positive-duration bins; "
                      "survey-weighted published estimates, not microdata or linked households."),
            "positive_day_bins": BINS,
            "bin_mass_sensitivity_percentage_points": HALF_PP,
            "monthly_and_daily_display_half_width_percentage_points": HUNDREDTH_PP_HALF,
            "mean_display_half_width_days": TENTH_PP_HALF,
            "literal_bin_display_half_width_percentage_points": {
                "2023": TENTH_PP_HALF, "2024": HALF_PP,
            },
            "rounding_scope": ("Closed display neighborhoods are sensitivity assumptions, "
                               "not verified publication rounding rules or sampling intervals."),
            "envelope_scope": ("Positive-duration mass must sum to one. Whole-bin extrema "
                               "allow arbitrary durations within the published intervals; no "
                               "printed midpoint mean or daily rate is imposed. Differences vary "
                               "both years independently."),
            "product_scope": ("USDA notes describe the product of monthly prevalence and average "
                              "days divided by 30 with categorized-day midpoint coding. Our product "
                              "and joint display checks condition on all fields sharing compatible "
                              "cohorts and scalar definitions; item-specific missingness/denominators "
                              "may differ. Mechanical products are not identities inferred from "
                              "the grouped publication, and mismatch does not identify its cause."),
            "interpretation": ("No day-level or household transitions, causal or behavioral "
                               "mechanism, sampling uncertainty, or real-world institutional effect "
                               "is identified by this diagnostic."),
        },
        "items": results,
    }


def _serialize_exact(value):
    if isinstance(value, Fraction):
        return str(value)
    raise TypeError(f"unsupported exact value: {type(value).__name__}")


def _guard_output(output, inputs):
    resolved_output = output.resolve()
    for source in inputs:
        if (resolved_output == source.resolve()
                or (output.exists() and source.exists() and output.samefile(source))):
            raise ValueError(f"output aliases pinned input: {source}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-source-dir", type=Path, help="optional directory of the two original PDFs")
    parser.add_argument("--output", type=Path, help="write report here instead of stdout")
    args = parser.parse_args()
    if args.output:
        inputs = [TRANSCRIPTION]
        if args.verify_source_dir is not None:
            inputs.extend(args.verify_source_dir / source["filename"]
                          for source in read_transcription()["sources"].values())
        try:
            _guard_output(args.output, inputs)
        except ValueError as error:
            parser.error(str(error))
    report = json.dumps(evaluate(args.verify_source_dir), indent=2, sort_keys=True,
                        default=_serialize_exact) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")


if __name__ == "__main__":
    main()
