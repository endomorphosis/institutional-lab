"""Fixed-input software fixture for processing and remedy clocks; no worlds."""
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
import json


@dataclass(frozen=True)
class Case:
    key: str
    filed: int
    work: int
    relief_due: int | None = None  # qualifying closure authorizes one relief slot


def median(values):
    ages = sorted(values)
    if not ages:
        return None
    k = len(ages) // 2
    return str(Fraction(ages[k] + ages[(len(ages) - 1) // 2], 2))


def simulate(cases, work_caps, relief_caps, age_floor, aged_at):
    if not work_caps or len(work_caps) != len(relief_caps):
        raise ValueError("nonempty work and relief calendars must align")
    if any(type(x) is not int or x < 0 for x in (*work_caps, *relief_caps, age_floor, aged_at)):
        raise ValueError("capacities, floor and age cutoff must be nonnegative integers")
    horizon = len(work_caps)
    by_id = {}
    for c in cases:
        if (type(c.key) is not str or not c.key or c.key in by_id or type(c.filed) is not int or c.filed >= horizon
                or type(c.work) is not int or c.work <= 0
                or (c.relief_due is not None and
                    (type(c.relief_due) is not int or not max(c.filed, 0) <= c.relief_due < horizon))):
            raise ValueError("invalid case ID, arrival, service requirement or relief due tick")
        by_id[c.key] = c

    remaining = {k: c.work for k, c in by_id.items() if c.filed < 0}
    closed, delivered = {}, {}
    trace = []
    for t, (work_cap, relief_cap) in enumerate(zip(work_caps, relief_caps, strict=True)):
        opening = len(remaining)
        authorized_opening = sum(by_id[k].relief_due is not None and k not in delivered for k in closed)
        new = sorted(k for k, c in by_id.items() if c.filed == t)
        remaining.update((k, by_id[k].work) for k in new)
        work, protected, closures = [], [], []
        for _ in range(work_cap):
            if not remaining:
                break
            aged = [k for k in remaining if t - by_id[k].filed >= aged_at]
            if len(protected) < age_floor and aged:
                k = min(aged, key=lambda k: (by_id[k].filed, k))
                protected.append(k)
            else:
                k = min(remaining, key=lambda k: (remaining[k], by_id[k].filed, k))
            work.append(k)
            remaining[k] -= 1
            if remaining[k] == 0:
                del remaining[k]
                closed[k] = t
                closures.append(k)

        eligible = sorted(
            (k for k in closed if by_id[k].relief_due is not None and k not in delivered),
            key=lambda k: (closed[k], k),
        )
        newly_authorized = sorted(k for k in closures if by_id[k].relief_due is not None)
        paid = eligible[:relief_cap]
        awaiting = eligible[len(paid):]
        delivered.update((k, t) for k in paid)
        aged_end = sorted(k for k in remaining if t - by_id[k].filed >= aged_at)
        trace.append(dict(tick=t, opening=opening, arrivals=new, effort=work, protected_effort=protected,
                          newly_closed=closures, open_remaining=dict(sorted(remaining.items())),
                          aged_open=aged_end, authorized_opening=authorized_opening,
                          newly_authorized=newly_authorized, deliveries=paid, awaiting_delivery=awaiting))
        if opening + len(new) != len(remaining) + len(closures):
            raise ArithmeticError("docket ledger failed")
        if authorized_opening + len(newly_authorized) != len(paid) + len(awaiting):
            raise ArithmeticError("authorized relief ledger failed")

    qualifying = sorted(k for k, c in by_id.items() if c.relief_due is not None)
    timely = [k for k in qualifying if k in delivered and delivered[k] <= by_id[k].relief_due]
    late = [k for k in qualifying if k in delivered and k not in timely]
    return dict(
        filed=len(by_id), closed=len(closed), pending=len(remaining),
        aged_pending=len(trace[-1]["aged_open"]),
        aged_pending_share=str(Fraction(len(trace[-1]["aged_open"]), len(remaining))) if remaining else None,
        closed_median_age=median(t - by_id[k].filed for k, t in closed.items()),
        qualifying=len(qualifying), timely=timely, delivered_late=late,
        authorized_undelivered=[k for k in qualifying if k in closed and k not in delivered],
        qualifying_still_open=[k for k in qualifying if k not in closed],
        work_used=sum(len(r["effort"]) for r in trace), trace=trace,
    )


CASES = (
    Case("old-A", -5, 4, 2), Case("old-B", -4, 4, 4), Case("old-C", -3, 4, 5),
    *(Case(f"new-{t}-{i}", t, 1, t if i == 0 and t in {1, 3} else None)
      for t in range(6) for i in range(3)),
)


def report():
    return {
        "schema": "institutional-lab/docket-priority-fixture/v1",
        "scope": "deterministic synthetic fixture, no regime or empirical calibration",
        "fixture": {"cases": [vars(case) for case in CASES], "work_caps": [3] * 6, "aged_at": 3},
        "trials": [
            dict(age_floor=f, relief_slots_per_tick=r,
                 **simulate(CASES, [3] * 6, [r] * 6, f, 3))
            for f, r in product(range(4), (0, 1, 2))
        ],
    }


if __name__ == "__main__":
    print(json.dumps(report(), separators=(",", ":"), sort_keys=True))
