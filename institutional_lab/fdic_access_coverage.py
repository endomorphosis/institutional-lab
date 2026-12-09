"""Sharp bounds for timely full spendability with incomplete linked records."""

from collections.abc import Iterable
from dataclasses import dataclass


def _natural(value: int, name: str) -> None:
    if type(value) is not int or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")


@dataclass(frozen=True)
class CoveredBalance:
    subject: str
    cents: int
    # Verified first day the whole balance became spendable; not an announcement,
    # intermediary receipt, or first date someone happened to observe the account.
    first_spendable_day: int | None

    def __post_init__(self) -> None:
        if not isinstance(self.subject, str) or not self.subject.strip():
            raise ValueError("subject is required")
        _natural(self.cents, "covered cents")
        if self.cents == 0:
            raise ValueError("covered balance must be positive")
        if self.first_spendable_day is not None:
            _natural(self.first_spendable_day, "first spendable day")


@dataclass(frozen=True)
class Mass:
    people: int
    cents: int


@dataclass(frozen=True)
class Bounds:
    observed_timely: Mass
    observed_late: Mass
    unknown: Mass

    @property
    def total(self) -> Mass:
        return Mass(
            self.observed_timely.people + self.observed_late.people + self.unknown.people,
            self.observed_timely.cents + self.observed_late.cents + self.unknown.cents,
        )

    @property
    def lower(self) -> Mass:
        return self.observed_timely

    @property
    def upper(self) -> Mass:
        return Mass(self.observed_timely.people + self.unknown.people,
                    self.observed_timely.cents + self.unknown.cents)


def _partition(
    deadline: int, units: Iterable[CoveredBalance]
) -> tuple[list[CoveredBalance], list[CoveredBalance], list[CoveredBalance]]:
    _natural(deadline, "deadline")
    timely, late, unknown = [], [], []
    ids = set()
    for unit in units:
        if unit.subject in ids:
            raise ValueError("duplicate subject in denominator")
        ids.add(unit.subject)
        if unit.first_spendable_day is None:
            unknown.append(unit)
        elif unit.first_spendable_day <= deadline:
            timely.append(unit)
        else:
            late.append(unit)
    if not ids:
        raise ValueError("coverage requires a nonempty population")
    return timely, late, unknown


def _measure(units: list[CoveredBalance]) -> Mass:
    return Mass(len(units), sum(row.cents for row in units))


def bound_at(deadline: int, units: Iterable[CoveredBalance]) -> Bounds:
    """Same disjoint units for count and balance; missing is neither timely nor late."""
    timely, late, unknown = _partition(deadline, units)
    return Bounds(_measure(timely), _measure(late), _measure(unknown))


def complete_at(deadline: int, units: Iterable[CoveredBalance],
                unknown_timely_subjects: Iterable[str]) -> Mass:
    """One hypothetical completion: every other unknown unit is late.

    It assigns only deadline status, not a calendar date or an actual payment.
    """
    timely, _, unknown = _partition(deadline, units)
    selected = set(unknown_timely_subjects)
    if not selected <= {row.subject for row in unknown}:
        raise ValueError("completion may only classify unknown subjects")
    return _measure(timely + [row for row in unknown if row.subject in selected])
