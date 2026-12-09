"""A finite timeline gate; day-level records do not measure actual votes or service."""
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Transition:
    vacancy: date
    motion: date
    poll: date
    oath: date

    def __post_init__(self):
        if not self.vacancy <= self.motion <= self.poll <= self.oath:
            raise ValueError("the chronology is out of order")

    @property
    def calendar_day_parts(self) -> tuple[int, int, int]:
        return ((self.motion-self.vacancy).days, (self.poll-self.motion).days,
                (self.oath-self.poll).days)

    def poll_by(self, cutoff: date) -> bool:
        return self.poll <= cutoff

    def oath_by(self, cutoff: date) -> bool:
        return self.oath <= cutoff


def interior_sittings(sittings: Iterable[date], start: date, end: date) -> tuple[date, ...]:
    """Strict endpoints: record only sitting dates wholly inside the date interval."""
    if start > end:
        raise ValueError("reversed sitting window")
    dates = tuple(sittings)
    if len(set(dates)) != len(dates):
        raise ValueError("duplicate sitting date")
    return tuple(sorted(d for d in dates if start < d < end))
