"""Coverage diagnostic for normalized, linked NREGS payment observations.

No survey-file parser, roster reconstruction, treatment effects, or fitting.
"""
from collections import Counter
from dataclasses import dataclass
from datetime import date
from enum import Enum
from fractions import Fraction
from typing import Iterable


class ReportedStatus(Enum):
    PAID = "paid"
    UNPAID = "unpaid"
    UNKNOWN = "unknown"


class Classification(Enum):
    TIMELY = "timely"
    LATE_RECEIPT = "late_receipt"
    UNPAID_AFTER_DEADLINE = "unpaid_after_deadline"
    INTERVIEW_TOO_EARLY = "interview_too_early"
    MISSING_INFORMATION = "missing_information"
    INCONSISTENT_DATES = "inconsistent_dates"
    UNLINKED_OWED_WEEK = "unlinked_owed_week"


@dataclass(frozen=True)
class LinkedWeek:
    key: str
    week_end: date | None
    interview: date | None
    reported_status: ReportedStatus
    collected: date | None = None

    def __post_init__(self) -> None:
        if not isinstance(self.key, str) or not self.key.strip():
            raise ValueError("week key must be a nonempty string")
        if not isinstance(self.reported_status, ReportedStatus):
            raise ValueError("reported status must be explicitly normalized")
        # A datetime would silently change same-calendar-day semantics.
        if any(d is not None and type(d) is not date
               for d in (self.week_end, self.interview, self.collected)):
            raise ValueError("normalized dates must be civil dates, not timestamps")


def classify_week(row: LinkedWeek) -> Classification:
    """Compare recorded civil dates to the fixed, inclusive day-14 endpoint."""
    end, interview, collected = row.week_end, row.interview, row.collected
    if row.reported_status is ReportedStatus.UNPAID and collected is not None:
        return Classification.INCONSISTENT_DATES
    if end is None or interview is None:
        return Classification.MISSING_INFORMATION
    if interview < end or collected is not None and not end <= collected <= interview:
        return Classification.INCONSISTENT_DATES
    if row.reported_status is ReportedStatus.PAID and collected is not None:
        if (collected - end).days <= 14:
            return Classification.TIMELY
        return Classification.LATE_RECEIPT
    if row.reported_status is ReportedStatus.UNPAID:
        if (interview - end).days > 14:
            return Classification.UNPAID_AFTER_DEADLINE
        return Classification.INTERVIEW_TOO_EARLY
    return Classification.MISSING_INFORMATION


@dataclass(frozen=True)
class Coverage:
    # Deterministic order, aggregate counts only.
    counts: tuple[tuple[Classification, int], ...]
    denominator: int | None
    timely_bounds: tuple[Fraction, Fraction] | None

    @property
    def observed(self) -> int:
        return sum(n for kind, n in self.counts if kind is not Classification.UNLINKED_OWED_WEEK)

    @property
    def resolved(self) -> int:
        return sum(n for kind, n in self.counts if kind in (
            Classification.TIMELY,
            Classification.LATE_RECEIPT,
            Classification.UNPAID_AFTER_DEADLINE,
        ))


def audit_coverage(
    rows: Iterable[LinkedWeek], *, owed_roster: Iterable[str] | None = None
) -> Coverage:
    """Use a caller-verified complete roster, or suppress the denominator and bounds.

    The caller must establish membership, key uniqueness at the underlying
    unit, completeness and record lineage before claiming empirical coverage.
    """
    roster = None
    if owed_roster is not None:
        if isinstance(owed_roster, (str, bytes)):
            raise ValueError("owed roster must be a collection of week keys")
        keys = tuple(owed_roster)
        if any(not isinstance(key, str) or not key.strip() for key in keys):
            raise ValueError("roster keys must be nonempty strings")
        roster = set(keys)
        if len(roster) != len(keys):
            raise ValueError("duplicate owed roster key")
    seen: set[str] = set()
    counts: Counter[Classification] = Counter()
    for row in rows:
        if row.key in seen:
            raise ValueError("duplicate linked week")
        if roster is not None and row.key not in roster:
            raise ValueError("linked week outside the owed roster")
        seen.add(row.key)
        counts[classify_week(row)] += 1
    denominator = None if roster is None else len(roster)
    bounds = None
    if denominator is not None:
        counts[Classification.UNLINKED_OWED_WEEK] = denominator - len(seen)
        if denominator:
            timely = counts[Classification.TIMELY]
            not_timely = counts[Classification.LATE_RECEIPT] + counts[Classification.UNPAID_AFTER_DEADLINE]
            bounds = Fraction(timely, denominator), Fraction(denominator - not_timely, denominator)
    return Coverage(tuple((kind, counts[kind]) for kind in Classification), denominator, bounds)
