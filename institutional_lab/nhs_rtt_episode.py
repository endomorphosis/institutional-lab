"""Limited synthetic RTT event trace, not a clinical rules engine or policy."""
from dataclasses import dataclass, replace
from typing import Literal

WITHIN_18_DAYS = 126
Kind = Literal["refer", "book", "first_miss_demonstrated", "first_miss_not_demonstrated",
               "patient_cancel", "provider_cancel", "patient_rebook_contact",
               "clinician_reoffer_decision", "attend", "later_miss_no_discharge", "definitive_treatment"]


@dataclass(frozen=True)
class Event:
    day: int
    kind: Kind
    appointment: int | None = None


@dataclass(frozen=True)
class Episode:
    initial_referral: int | None = None
    clock_start: int | None = None
    appointment: int | None = None
    first_attendance: int | None = None
    treated_at: int | None = None
    treated_clock_start: int | None = None
    nullified_periods: tuple[tuple[int, int], ...] = ()


def transition(s: Episode, e: Event) -> Episode:
    if e.kind == "refer":
        if s.initial_referral is not None:
            raise ValueError("one initial same-condition referral in this model")
        return replace(s, initial_referral=e.day, clock_start=e.day)
    if s.initial_referral is None or s.treated_at is not None:
        raise ValueError("event outside the untreated referral trace")
    if e.kind in ("patient_rebook_contact", "clinician_reoffer_decision"):
        # In a non-nullified arm this administrative event does not replace a clock.
        return s if s.clock_start is not None else replace(s, clock_start=e.day)
    if s.clock_start is None:
        raise ValueError("no open reporting clock")
    if e.kind == "book":
        if e.appointment is None or e.appointment < e.day or s.appointment is not None:
            raise ValueError("booking requires an available current/future date and no reserved appointment")
        return replace(s, appointment=e.appointment)
    if e.kind in ("provider_cancel", "patient_cancel"):
        if s.appointment is None or e.day > s.appointment:
            raise ValueError("cancellation requires a current/future booking")
        return replace(s, appointment=None)
    if e.kind in ("first_miss_demonstrated", "first_miss_not_demonstrated",
                  "attend", "later_miss_no_discharge"):
        if s.appointment != e.day:
            raise ValueError("attendance outcome must concern the booked day")
        if e.kind.startswith("first_miss"):
            if s.first_attendance is not None or s.nullified_periods:
                raise ValueError("scoped first miss must follow the original referral, not a restart or attendance")
            if e.kind == "first_miss_demonstrated":
                return replace(s, appointment=None, clock_start=None,
                               nullified_periods=((s.clock_start, e.day),))
        elif e.kind == "attend":
            return replace(s, appointment=None,
                           first_attendance=e.day if s.first_attendance is None else s.first_attendance)
        elif s.first_attendance is None:
            raise ValueError("later miss requires an earlier attendance")
        return replace(s, appointment=None)
    if e.kind == "definitive_treatment":
        if s.first_attendance is None:
            raise ValueError("scoped treatment traces require prior or same-day attendance")
        return replace(s, treated_at=e.day, treated_clock_start=s.clock_start,
                       appointment=None, clock_start=None)
    raise ValueError("unknown event")


def replay(events: tuple[Event, ...], through: int) -> Episode:
    if type(through) is not int or through < 0:
        raise ValueError("snapshot day must be a nonnegative integer")
    for i, e in enumerate(events):
        if type(e.day) is not int or e.day < 0 or (i and e.day < events[i - 1].day):
            raise ValueError("events must be supplied in chronological order")
        if (e.appointment is not None and type(e.appointment) is not int) or (
                e.kind != "book" and e.appointment is not None):
            raise ValueError("only a booking carries an integer slot date")
    s = Episode()
    for e in events:
        if e.day > through:
            break
        s = transition(s, e)
    return s


def view(states: tuple[Episode, ...], day: int) -> dict:
    clocks = [day - s.clock_start for s in states if s.clock_start is not None]
    valid = len(clocks)
    timely = sum(age <= WITHIN_18_DAYS for age in clocks)
    return {
        "incomplete_rtt": valid,
        "incomplete_within_18_weeks": timely,
        "share_n_over_d": [timely, valid] if valid else None,
        "initial_referrals_untreated": sum(s.initial_referral is not None and s.treated_at is None for s in states),
        "definitive_treatments": sum(s.treated_at is not None for s in states),
    }


def elapsed(s: Episode) -> dict:
    start, treated, age = s.initial_referral, s.treated_at, s.treated_clock_start
    return {
        "initial_to_attendance_days": s.first_attendance - start if start is not None and s.first_attendance is not None else None,
        "initial_to_treatment_days": treated - start if treated is not None and start is not None else None,
        "reported_completed_treatment_days": treated - age if treated is not None and age is not None else None,
    }
