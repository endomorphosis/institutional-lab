"""Derive expected choices from opening candidate attributes and raw receipts."""

from empirical.succession.observer import ObservedExecutiveWorld
from empirical.succession.vacancy_policy import ChildPriorityWorld
from .assay import fixture


def check():
    for mode in ("eligible_children", "funded_removal", "no_children"):
        base, pid, _ = fixture(ObservedExecutiveWorld, mode)
        child, _, _ = fixture(ChildPriorityWorld, mode)
        for w in (base, child):
            w.step()
        assert base.report() == child.report()
        # Use the baseline's site roster and actual pending receipt before selecting.
        due = base.pending_removals.get(0)
        excluded = due["pid"] if due and due["effective_tick"] <= 2 else None
        candidates = sorted(p.pid for p in base.living(group=0, adult=True)
                            if p.pid != excluded and base._eligible(p))
        kids = [x for x in candidates if pid in base.people[x].parents]
        old_alive = base.people[pid].alive
        ages = {x: base.people[x].age for x in kids}
        expected = candidates[2 % len(candidates)]
        alternative = expected
        if kids and not old_alive:
            oldest_age = max(ages.values())
            alternative = min(x for x, age in ages.items() if age == oldest_age)
        for w, wanted in ((base, expected), (child, alternative)):
            w.set_actions([dict(rebate=0, divert=False) for _ in range(3)])
            w.step()
            actual, = [r for r in w.report()["mechanism_events"] if
                       r["event"] == "executive_transition" and r["group"] == 0
                       and r["effective_tick"] == 2]
            assert actual["old"] == pid and actual["new"] == wanted
            assert actual["reason"] == ("funded_detection_removal" if excluded is not None else "vacancy")
    print("Raw transition receipts agree with independent roster-based choices in all six runs.")


if __name__ == "__main__":
    check()
