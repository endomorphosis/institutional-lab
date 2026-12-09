"""Finite day-clock accounting for an authority basis, separate from actor identity."""
from dataclasses import dataclass
from datetime import date

BASIS = ("appointed", "elected_unexpired", "elected_full")


@dataclass(frozen=True)
class AuthoritySpell:
    holder: str
    basis: str
    start: date
    stop: date

    def __post_init__(self):
        if (not self.holder or self.basis not in BASIS or
                type(self.start) is not date or type(self.stop) is not date or self.stop <= self.start):
            raise ValueError("valid holder, basis and nonempty date interval required")


def summarize(spells: list[AuthoritySpell], start: date, stop: date) -> dict:
    """Clip nonoverlapping spells to [start, stop); leave uncovered dates unclassified.

    Dates are a coarse observation convention, not durations of actual activity.
    Adjacent transitions count only inside the window, and gaps are not bridged.
    """
    if type(start) is not date or type(stop) is not date or stop <= start:
        raise ValueError("valid nonempty observation window required")
    ordered = sorted(spells, key=lambda span: span.start)
    for left, right in zip(ordered, ordered[1:]):
        if left.stop > right.start:
            raise ValueError("overlapping spells double count one seat")
    days_by_basis = dict.fromkeys(BASIS, 0)
    days_by_holder: dict[str, int] = {}
    for span in ordered:
        days = max(0, (min(span.stop, stop) - max(span.start, start)).days)
        if days:
            days_by_basis[span.basis] += days
            days_by_holder[span.holder] = days_by_holder.get(span.holder, 0) + days
    transitions = [(x, y) for x, y in zip(ordered, ordered[1:])
                   if x.stop == y.start and start < y.start < stop]
    occupied = sum(days_by_basis.values())
    return {
        "window_days": (stop - start).days,
        "classified_occupied_date_slots": occupied,
        "unclassified_date_slots": (stop - start).days - occupied,
        "date_slots_by_basis": days_by_basis,
        "date_slots_by_holder": days_by_holder,
        "within_window_basis_changes": sum(x.basis != y.basis for x, y in transitions),
        "within_window_holder_changes": sum(x.holder != y.holder for x, y in transitions),
    }
