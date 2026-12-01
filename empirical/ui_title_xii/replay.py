"""Separate interim observed Title XII exposure from endpoint and gross draws."""
from calendar import monthrange
from datetime import date
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from .freeze import DETAIL_PAGES, SHA256, SOURCE, render


HERE = Path(__file__).resolve().parent
OBS = HERE / "observations.json"
FIELDS = {"outstanding_jan1", "peak_month_end", "peak_before_2020"}


def aligned_peak(details):
    if not details:
        raise ValueError("a nonempty group is required")
    maxima = []
    dates = set()
    for row in details:
        value = row["peak_month_end"]
        if type(value) is not int or value < 0:
            raise ValueError("expected nonnegative integer stock")
        d = date.fromisoformat(row["date_of_peak"])
        if d.year != 2020 or d.day != monthrange(d.year, d.month)[1]:
            raise ValueError("expected a 2020 month-end peak date")
        dates.add(d.isoformat())
        maxima.append(value)
    aligned = len(dates) == 1
    return {
        "component_peak_sum": sum(maxima),
        "reported_peak_dates": sorted(dates),
        "aligned_peak_date": min(dates) if aligned else None,
        "aggregate_observed_peak_when_aligned": sum(maxima) if aligned else None,
        "aggregate_peak_outer_bounds": [sum(maxima) if aligned else max(maxima), sum(maxima)],
    }


def advance_path(deltas):
    deltas = tuple(deltas)
    closes = []
    debt = 0
    for change in deltas:
        if type(change) is not int:
            raise ValueError("expected integer advance or repayment")
        debt += change
        if debt < 0:
            raise ValueError("repayment exceeds debt")
        closes.append(debt)
    return {
        "opening": 0, "end": debt, "monthly_net_changes": list(deltas), "closes": closes,
        "gross_advances": sum(max(0, x) for x in deltas),
        "gross_repayments": sum(max(0, -x) for x in deltas),
        "peak": max([0, *closes]),
    }


def build(raw):
    data = json.loads(raw)
    if (data["schema"] != "institutional-lab/title-xii-2021-projection/v1"
            or data["pdf_url"] != SOURCE or data["pdf_sha256"] != SHA256 or data["table_page"] != 63):
        raise ValueError("unexpected source edition")
    rows, details = data["table_rows"], data["state_details"]
    if len(rows) != 53 or set(details) != set(DETAIL_PAGES):
        raise ValueError("unexpected roster")
    for row in rows.values():
        if set(row) != FIELDS or any(type(n) is not int or n < 0 for n in row.values()):
            raise ValueError("invalid reported stock entries")
    peaks = {s for s, r in rows.items() if r["peak_month_end"] > 0}
    endpoints = {s for s, r in rows.items() if r["outstanding_jan1"] > 0}
    missed = sorted(peaks - endpoints)
    if set(missed) != set(details):
        raise ValueError("detail roster does not cover all missed jurisdictions")
    for s, row in details.items():
        if (row["page"] != DETAIL_PAGES[s] or type(row["outstanding_jan1"]) is not int
                or row["outstanding_jan1"] != rows[s]["outstanding_jan1"]
                or row["peak_month_end"] != rows[s]["peak_month_end"]
                or type(row["gross_advances_since_2020_start"]) is not int
                or row["gross_advances_since_2020_start"] < 0):
            raise ValueError("invalid or unreconciled state detail")
    return {
        "schema": "institutional-lab/ui-title-xii-endpoint/v1",
        "pdf_sha256": SHA256,
        "projection_sha256": sha256(raw).hexdigest(),
        "pdf_url": SOURCE,
        "scope": "stock and gross advances from the 2021 DOL solvency report, not benefit payments",
        "jurisdictions": len(rows),
        "positive_peak_jurisdictions": sorted(peaks),
        "positive_jan1_jurisdictions": sorted(endpoints),
        "missed_by_jan1": missed,
        "missed_share_of_positive_peaks": str(Fraction(len(missed), len(peaks))),
        "jan1_larger_than_printed_month_end_peak": {
            s: r["outstanding_jan1"] - r["peak_month_end"] for s, r in rows.items()
            if r["outstanding_jan1"] > r["peak_month_end"]},
        "missed_group": {
            "details": details,
            "gross_advances": sum(r["gross_advances_since_2020_start"] for r in details.values()),
            "outstanding_jan1": sum(r["outstanding_jan1"] for r in details.values()),
            **aligned_peak(list(details.values())),
        },
        "previous_benchmark_states": {s: rows[s] for s in ("OREGON", "WASHINGTON")},
        "synthetic_constant_flow_different_peak": {
            "draws_first": advance_path((5, 5, -5, -5)),
            "alternating": advance_path((5, -5, 5, -5)),
        },
    }


if __name__ == "__main__":
    print(render(build(OBS.read_bytes())), end="")
