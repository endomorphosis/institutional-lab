"""Replay a pinned FDIC table and a separate, conditional funding comparison."""

import csv
from dataclasses import asdict, dataclass
from datetime import date
import hashlib
import json
from pathlib import Path
import re

from institutional_lab.fdic_dividend_deadline import Receipt, funding_at

HERE = Path(__file__).resolve().parent
SCALE = 100_000  # 100.000 percent, in thousandths of a percentage point
FUND = "10030"
CLOSED = date(2009, 1, 23)
FIELDS = (
    "fund", "closed_date", "dividend_type", "priority",
    "paid_pct", "total_paid_pct", "pay_date",
)
CAPTURED_ROWS = 9
OPENING_CENTS, DUE_CENTS, CLAIM_CENTS, DEADLINE = 20_000, 50_000, 100_000, 365
LAGS = (0, 207, 208)
HORIZONS = (0, 30, 157, 158, 180, 365, 382, 730, 942, 943, 3352, 5165)


@dataclass(frozen=True)
class Posting:
    day: int
    pay_date: date
    dividend_type: str
    source_priority_label: str
    rate: int
    published_total: int


def _date(value: str) -> date:
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError("date is not canonical ISO")
    return result


def _rate(value: str) -> int:
    if not re.fullmatch(r"[0-9]{1,3}\.[0-9]{3}", value):
        raise ValueError("rate must be a percentage to three decimals")
    result = int(value.replace(".", ""))
    if not (0 < result <= SCALE):
        raise ValueError("rate must be positive and at most 100.000 percent")
    return result


def read_postings(path: Path) -> tuple[Posting, ...]:
    """Parse this capture only; never assume that an arbitrary FDIC series has this shape."""
    rows: list[Posting] = []
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("unexpected capture columns")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError("malformed capture row")
            if row["fund"] != FUND or _date(row["closed_date"]) != CLOSED:
                raise ValueError("wrong fund or close date")
            kind, priority = row["dividend_type"], row["priority"]
            if kind not in {"TRADITIONAL", "FINAL"} or priority not in {"DEPOSITOR", "DEPOSITORS"}:
                raise ValueError("wrong dividend type or priority")
            pay_date = _date(row["pay_date"])
            day = (pay_date - CLOSED).days
            rate, cumulative = _rate(row["paid_pct"]), _rate(row["total_paid_pct"])
            if day < 0 or cumulative < rate or (
                rows and (day <= rows[-1].day or cumulative < rows[-1].published_total)
            ):
                raise ValueError("invalid or out-of-order posting")
            rows.append(Posting(day, pay_date, kind, priority, rate, cumulative))
    if (len(rows) != CAPTURED_ROWS or rows[-1].dividend_type != "FINAL" or
            any(r.dividend_type == "FINAL" for r in rows[:-1])):
        raise ValueError("incomplete or inconsistent capture")
    return tuple(rows)


def published_as_of(rows: tuple[Posting, ...], day: int) -> Posting | None:
    """Return the last recorded posting as of day, not zero recovery if none."""
    return next((row for row in reversed(rows) if row.day <= day), None)


def _observations(rows: tuple[Posting, ...]) -> dict:
    entries, summed = [], 0
    for row in rows:
        summed += row.rate
        entries.append({
            "day": row.day,
            "pay_date": row.pay_date.isoformat(),
            "dividend_type": row.dividend_type,
            "source_priority_label": row.source_priority_label,
            "paid": row.rate,
            "total_paid_as_displayed": row.published_total,
            "running_sum_of_displayed_paid": summed,
            "displayed_total_minus_running_sum": row.published_total - summed,
        })
    first_half = next((row for row in rows if row.published_total >= SCALE // 2), None)
    return {
        "fund": FUND,
        "closed": CLOSED.isoformat(),
        "rate_unit": "thousandths of a percentage point",
        "first_reported_total_at_least_half_day": first_half.day if first_half else None,
        "postings": entries,
        "as_of": [
            {
                "day": day,
                "total_paid_as_displayed": row.published_total if (
                    row := published_as_of(rows, day)
                ) else None,
            }
            for day in HORIZONS
        ],
    }


def _comparison(rows: tuple[Posting, ...]) -> dict:
    # No rounding, no correction of the display mismatch, and no use of reported
    # totals as receipts. The stipulated claim base makes each amount integral.
    amounts = []
    for row in rows:
        cents, remainder = divmod(CLAIM_CENTS * row.rate, SCALE)
        if remainder:
            raise ValueError("the stipulated payment is not integral in cents")
        amounts.append(cents)
    terminal = rows[-1].day + max(LAGS)
    results = []
    for lag in LAGS:
        schedule = tuple(Receipt(row.day + lag, cents) for row, cents in zip(rows, amounts))
        by_due = funding_at(OPENING_CENTS, DUE_CENTS, DEADLINE, schedule)
        end = funding_at(OPENING_CENTS, DUE_CENTS, terminal, schedule)
        results.append({
            "lag_days": lag,
            "first_clear_day": schedule[0].clear_day,
            "at_cutoff": {**asdict(by_due), "funded": by_due.funded},
            "terminal_gross_cash_cents": end.cash_cents,
            "terminal_receipts_cents": end.receipts_cents,
        })
    return {
        "basis": "stipulated already-allowed claim; displayed increments; not observed receipts",
        "claim_cents": CLAIM_CENTS,
        "opening_cents": OPENING_CENTS,
        "due_cents": DUE_CENTS,
        "cutoff_day_inclusive": DEADLINE,
        "terminal_inspection_day": terminal,
        "cases": results,
    }


def report() -> dict:
    capture = HERE / "centennial.csv"
    raw = capture.read_bytes()
    pinned = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))["projection"]
    digest = hashlib.sha256(raw).hexdigest()
    if digest != pinned["sha256"] or len(raw) != pinned["bytes"]:
        raise ValueError("captured projection does not match hash and length")
    rows = read_postings(capture)
    return {
        "schema": "institutional-lab/fdic-dividend-deadline/v1",
        "projection_sha256": digest,
        "observed_fdic_display": _observations(rows),
        "synthetic_deadline_funding": _comparison(rows),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
