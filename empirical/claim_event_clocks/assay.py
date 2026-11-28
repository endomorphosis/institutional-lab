"""Translate dated primary-source claims into signed calendar-day intervals."""
from collections import Counter
from datetime import date
from hashlib import sha256
import json
from pathlib import Path


INPUT = Path(__file__).with_name("wells_fargo.json")


def day(value):
    if type(value) is not str:
        raise ValueError("canonical calendar date required")
    out = date.fromisoformat(value)
    if out.isoformat() != value:
        raise ValueError("canonical calendar date required")
    return out


def lags(window, origin):
    """A missing implementation date remains missing, not a zero-day lag."""
    if window is None:
        return None
    lo, hi = map(day, window)
    if lo > hi:
        raise ValueError("reversed implementation interval")
    zero = day(origin)
    return [(lo - zero).days, (hi - zero).days]


def order(interval):
    if interval is None:
        return "unobserved"
    lo, hi = interval
    if hi < 0:
        return "before"
    if lo > 0:
        return "after"
    if lo == hi == 0:
        return "same_day"
    return "not_identified"


def analyze(data):
    if data["schema"] != "institutional-lab/claim-event-clocks/v1":
        raise ValueError("unsupported evidence schema")
    people, sources = data["executives"], data["sources"]

    def check_refs(refs):
        if not refs or len(set(refs)) != len(refs) or any(k not in sources for k in refs):
            raise ValueError("missing, duplicate, or unknown source reference")

    for person in people.values():
        check_refs(person["sources"])
        if day(person["office_end"]) > day(person["employment_end"]):
            raise ValueError("office date follows departure")
        if person["temporary_exercise_restriction_start"] is not None:
            day(person["temporary_exercise_restriction_start"])

    out, seen = [], set()
    for action in data["actions"]:
        check_refs(action["sources"])
        if action["id"] in seen:
            raise ValueError("duplicate action identifier")
        seen.add(action["id"])
        person = people[action["executive"]]
        office, employment = person["office_end"], person["employment_end"]
        decision, window = action["decision_date"], action["implementation_window"]
        day(decision)
        after_decision = lags(window, decision)
        if after_decision is not None and after_decision[0] < 0:
            raise ValueError("this recorded action precedes its coded authorizing decision")
        by_office = lags(window, office)
        by_employment = lags(window, employment)
        out.append({
            "id": action["id"],
            "kind": action["kind"],
            "implementation_days_from_decision": after_decision,
            "implementation_days_from_office_end": by_office,
            "implementation_days_from_employment_end": by_employment,
            "order_vs_office_end": order(by_office),
            "order_vs_employment_end": order(by_employment),
        })
    return {
        "issuer": data["issuer"],
        "selection": data["selection"],
        "executive_clocks": people,
        "actions": out,
        "counts_by_office_clock": dict(Counter(x["order_vs_office_end"] for x in out)),
        "counts_by_employment_clock": dict(Counter(x["order_vs_employment_end"] for x in out)),
        "scope": "Documented action implementation, not asset repricing dates or a rate sample.",
    }


def report():
    source = INPUT.read_bytes()
    return {"fixture_sha256": sha256(source).hexdigest(), **analyze(json.loads(source))}


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
