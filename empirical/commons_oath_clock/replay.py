"""Replay a three-constituency same-poll cohort, separate from a synthetic clock stress."""
import csv
from datetime import date, timedelta
import hashlib
import json
from pathlib import Path

from institutional_lab.commons_oath_clock import Transition, interior_sittings

HERE = Path(__file__).resolve().parent
POLL, FIRST_OATH = date(2023,7,20), date(2023,9,4)
COHORT = ("Selby and Ainsty", "Somerton and Frome", "Uxbridge and South Ruislip")
DAYS = (28, 35, 36, 38, 42, 46, 76, 77, 82, 83, 84)
EVENT_FIELDS = ("constituency", "stewardship_appointment", "writ_motion", "poll", "sworn_or_affirmed")


def canonical_date(value: str) -> date:
    result = date.fromisoformat(value)
    if value != result.isoformat():
        raise ValueError("expected a canonical full ISO date")
    return result


def chronology(path: Path) -> dict[str, Transition]:
    cases = {}
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        if tuple(next(reader, ())) != EVENT_FIELDS:
            raise ValueError("unexpected chronology header")
        for place, start, mot, poll, oath in reader:
            if place in cases:
                raise ValueError("duplicate constituency")
            row = Transition(*(canonical_date(x) for x in (start, mot, poll, oath)))
            if (row.poll,row.oath) != (POLL,FIRST_OATH):
                raise ValueError("outside the defined same-poll cohort")
            cases[place] = row
    if tuple(cases) != COHORT:
        raise ValueError("incomplete or out-of-order same-poll cohort")
    return cases


def sitting_dates(path: Path) -> tuple[date, ...]:
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        if next(reader, ()) != ["commons_chamber_sitting_date"]:
            raise ValueError("unexpected sitting-date header")
        dates = tuple(canonical_date(x) for (x,) in reader)
    if (dates != tuple(sorted(set(dates))) or not dates or
            (dates[0],dates[-1]) != (date(2023,6,12),FIRST_OATH) or POLL not in dates):
        raise ValueError("invalid bounded sitting capture")
    return dates


def report() -> dict:
    pins = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    observed_sha = {}
    for name,pin in pins["projections"].items():
        raw = (HERE / name).read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        if len(raw) != pin["bytes"] or digest != pin["sha256"]:
            raise ValueError(f"{name} capture pin mismatch")
        observed_sha[name] = digest
    cases, sittings = chronology(HERE / "events.csv"), sitting_dates(HERE / "sittings.csv")
    intervals = {}
    for name, row in cases.items():
        a,b,c = row.calendar_day_parts
        intervals[name] = {
            "vacancy_to_motion_days":a, "motion_to_poll_days":b, "poll_to_oath_days":c,
            "vacancy_to_poll_days":a+b, "vacancy_to_oath_days":a+b+c,
            "motion_to_oath_days":b+c,
            "strict_vacancy_to_poll_sitting_dates":len(interior_sittings(sittings,row.vacancy,row.poll)),
            "strict_poll_to_oath_sitting_dates":len(interior_sittings(sittings,row.poll,row.oath)),
        }
    day_check = []
    for horizon in DAYS:
        span = timedelta(days=horizon)
        day_check.append({
            "days":horizon,
            "poll_by_from_vacancy":sum(x.poll_by(x.vacancy+span) for x in cases.values()),
            "oath_by_from_vacancy":sum(x.oath_by(x.vacancy+span) for x in cases.values()),
            "poll_by_from_motion":sum(x.poll_by(x.motion+span) for x in cases.values()),
            "oath_by_from_motion":sum(x.oath_by(x.motion+span) for x in cases.values()),
            "oath_by_from_poll":sum(x.oath_by(x.poll+span) for x in cases.values()),
        })
    # Stress only: the added sitting date was not in the House's actual record.
    synthetic = date(2023,8,14)
    hypothetical = (*sittings,synthetic)
    return {
        "schema":"institutional-lab/commons-oath-clock/v1",
        "projection_sha256":observed_sha,
        "documentary_clock":{"poll":POLL.isoformat(),"sworn_or_affirmed":FIRST_OATH.isoformat(),
                             "cases":intervals,"calendar_cutoffs_inclusive":day_check,
                             "bounded_sitting_dates_including_endpoints":len(sittings)},
        "synthetic_calendar_stress":{
            "unchanged_calendar_gap_days":(FIRST_OATH-POLL).days,
            "hypothetical_added_sitting":synthetic.isoformat(),
            "observed_strict_interior_count":len(interior_sittings(sittings,POLL,FIRST_OATH)),
            "hypothetical_strict_interior_count":len(interior_sittings(hypothetical,POLL,FIRST_OATH)),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(),indent=2,sort_keys=True))
