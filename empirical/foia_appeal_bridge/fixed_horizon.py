"""Compare closure and recorded disposition at fixed incoming-appeal follow-up."""

import argparse
from datetime import date, timedelta
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path

from empirical.foia_appeal_bridge import replay as bridge

HORIZONS = (30, 60, 90, 180)
BASELINE = Path(__file__).with_name("report.json")
BASELINE_SHA256 = "ea280d831ec2799047e6a02b6ca748d8bf7ed8b1ca1d9e04ad0a183caaf70176"


def _render(report):
    return json.dumps(report, sort_keys=True, indent=2) + "\n"


def _rate(count, total):
    return str(Fraction(count, total)) if total else None


def _partition(landmark_outcomes):
    counts = {tag: 0 for tag in bridge.OUTCOMES}
    for tag in landmark_outcomes:
        counts[tag] += 1
    total = sum(counts.values())
    closed = total - counts["pending"]
    reverse = bridge._remand(counts)
    if not 0 <= reverse <= closed <= total:
        raise ArithmeticError("outcome partition fails to reconcile")
    return {
        "cohort_count": total,
        "outcomes": counts,
        "closed_count": closed,
        "recorded_reversal_or_remand_count": reverse,
        "closure_incidence": _rate(closed, total),
        "recorded_reversal_or_remand_incidence": _rate(reverse, total),
    }


def _outcome_at(a, landmark):
    return a.outcome if a.closed is not None and a.closed <= landmark else "pending"


def summarize_cohort(incoming, fy):
    """One fixed eligibility cutoff across every relative-day landmark."""
    start, end = date(fy - 1, 10, 1), date(fy, 9, 30)
    last_eligible = end - timedelta(days=HORIZONS[-1])
    eligible, late = [], []
    for appeal in incoming:
        if not start <= appeal.received <= end:
            raise ValueError("follow-up expects only incoming fiscal-year appeals")
        if appeal.closed is None:
            if appeal.outcome != "pending":
                raise ValueError("unclosed appeal must be pending")
        elif not (appeal.received <= appeal.closed <= end and
                  appeal.outcome in bridge.OUTCOMES and appeal.outcome != "pending"):
            raise ValueError("invalid closure date or disposition")
        (eligible if appeal.received <= last_eligible else late).append(appeal)

    prior = _partition("pending" for _ in eligible)
    by_horizon = {}

    def check_nested(previous, current):
        nonpending = set(bridge.OUTCOMES) - {"pending"}
        if (previous["cohort_count"] != current["cohort_count"]
                or any(current["outcomes"][tag] < previous["outcomes"][tag] for tag in nonpending)
                or current["outcomes"]["pending"] > previous["outcomes"]["pending"]):
            raise ArithmeticError("fixed-cohort landmark partition not cumulative")

    for days in HORIZONS:
        current = _partition(_outcome_at(a, a.received + timedelta(days=days)) for a in eligible)
        check_nested(prior, current)
        by_horizon[str(days)] = current
        prior = current

    eligible_end = _partition(_outcome_at(a, end) for a in eligible)
    late_end = _partition(_outcome_at(a, end) for a in late)
    all_end = _partition(_outcome_at(a, end) for a in (*eligible, *late))
    check_nested(prior, eligible_end)
    if any(all_end["outcomes"][tag] != eligible_end["outcomes"][tag] + late_end["outcomes"][tag]
           for tag in bridge.OUTCOMES):
        raise ArithmeticError("eligible and late receipts do not reconcile to full incoming cohort")
    return {
        "fiscal_start": start.isoformat(),
        "fiscal_end_inclusive": end.isoformat(),
        "last_eligible_receipt_date_inclusive": last_eligible.isoformat(),
        "cohort_cutoff_eligible": len(eligible),
        "cohort_cutoff_excluded_late": len(late),
        "fixed_horizons_days": by_horizon,
        "year_end_eligible_only": eligible_end,
        "year_end_excluded_late_only": late_end,
        "year_end_all_incoming": all_end,
    }


def _delta(first, second, key):
    left, right = first[key], second[key]
    return None if left is None or right is None else str(Fraction(right) - Fraction(left))


def replay(source):
    raw_baseline = bridge._pin(BASELINE, BASELINE_SHA256)
    bridge_years, details, records = {}, {}, {}
    receipts = {}
    for fy, (csv_sha, xml_sha) in bridge.SOURCES.items():
        suffix = str(fy)[-2:]
        raw = bridge._pin(source / (suffix + ".csv"), csv_sha)
        xml = bridge._pin(source / (suffix + ".xml"), xml_sha)
        published = bridge._xml_summary(xml)
        rows, appeals = bridge.read_appeals(StringIO(
            raw.decode("utf-8-sig" if fy == 2024 else "cp1252"), newline=""
        ), fy)
        opening, incoming, info = bridge.summarize(rows, appeals, published, fy)
        records[fy] = appeals, opening, incoming
        bridge_years[str(fy)] = info
        result = summarize_cohort(incoming.values(), fy)
        if result["year_end_all_incoming"]["outcomes"] != info["new_receipts_outcomes"]:
            raise ValueError("year-end outcomes do not replay the pinned bridge")
        details[str(fy)] = result
        receipts[str(fy)] = {
            "csv_sha256": csv_sha, "csv_bytes": len(raw), "xml_sha256": xml_sha, "xml_bytes": len(xml),
        }
    _, next_opening, next_incoming = records[2025]
    baseline = {
        "source_csv_xml_sha256": bridge.SOURCES,
        "years": bridge_years,
        "fiscal_boundary_linkage": bridge.compare(records[2024][0], next_opening, next_incoming),
    }
    if _render(baseline).encode("utf-8") != raw_baseline:
        raise ValueError("source replay differs from the pinned bridge report")
    old, new = details["2024"], details["2025"]
    sections = {f"day_{days}": (old["fixed_horizons_days"][str(days)], new["fixed_horizons_days"][str(days)])
                for days in HORIZONS}
    for name in ("year_end_all_incoming", "year_end_eligible_only", "year_end_excluded_late_only"):
        sections[name] = old[name], new[name]
    return {
        "schema": "institutional-lab/doj-foia-incoming-appeals-fixed-horizon/v1",
        "provenance": {
            "bridge_report_sha256": BASELINE_SHA256,
            "bridge_report_bytes": len(raw_baseline),
            "raw_doj_fiscal_files": receipts,
        },
        "horizons_calendar_days_inclusive": list(HORIZONS),
        "scope": [
            "DOJ OIP incoming appeals in each pinned fiscal report. One set per year: fiscal-year receipts "
            "whose 180-day calendar landmark is no later than September 30; use this same set at all day cutoffs.",
            "Received date is day zero. A recorded closing date through and including the landmark counts as "
            "closed; later or no closure is pending at that landmark. For each closed appeal use the disposition "
            "as recorded in the fiscal file, not a separately observed date for entry of the disposition.",
            "Recorded reversal-or-remand pools partial and full combined source labels, not reversals alone "
            "or relief actually delivered. Blank dispositions on closed rows remain unknown. Both incidences "
            "use all eligible incoming appeals, not closed-only denominators.",
            "Year-end comparators include every incoming appeal, only the eligible cohort, and the excluded "
            "late cohort separately. September 30 comparators have unequal follow-up by receipt date.",
            "Descriptive cohorts from separate fiscal years; not the same appeals, not a duration-adjusted "
            "causal or performance estimate, and not resident sanctions, motive, compliance, or a final remedy. "
            "No identifiers are released.",
        ],
        "years": details,
        "fy25_minus_fy24_incidence_differences": {
            label: {key: _delta(a, b, key)
                    for key in ("closure_incidence", "recorded_reversal_or_remand_incidence")}
            for label, (a, b) in sections.items()
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="directory with pinned 24.csv/xml and 25.csv/xml")
    parser.add_argument("--output", type=Path, help="new path (never overwritten)")
    args = parser.parse_args()
    output = _render(replay(args.source))
    if args.output is None:
        print(output, end="")
    else:
        with args.output.open("x", encoding="utf-8") as file:
            file.write(output)


if __name__ == "__main__":
    main()
