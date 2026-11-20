"""Paired fixture: same mortality shock and eligible pool, different selector."""

from dataclasses import asdict
import json

from empirical.succession.observer import ObservedExecutiveWorld
from empirical.succession.vacancy_policy import ChildPriorityWorld
from validation.v17_mechanisms.common_fixture import make_world


def fixture(cls, mode):
    w, _ = make_world(world_class=cls, probability=0)
    old = w.executives[0]
    eligible = [p.pid for p in w.living(group=0, adult=True) if w._eligible(p) and p.pid != old]
    assert len(eligible) > 4
    # Choose fixed pre-opening IDs strictly away from the rotating baseline's expected choice.
    sibling_ids = eligible[-2:]
    if mode != "no_children":
        for i, pid in enumerate(sibling_ids):
            p = w.people[pid]
            p.parents = (old, eligible[0])
            p.age = w.config.maturity + 1 + i
    if mode != "funded_removal":
        w.people[old].age = w.config.maximum_age - 1
    else:
        w.set_actions([dict(rebate=0, divert=i == 0) for i in range(3)])
    return w, old, tuple(sibling_ids)


def evaluate():
    cases = {}
    for mode in ("eligible_children", "no_children", "funded_removal"):
        a, old, children = fixture(ObservedExecutiveWorld, mode)
        b, _, _ = fixture(ChildPriorityWorld, mode)
        for w in (a, b):
            w.step()
        assert a.report() == b.report()
        inputs = dict(incumbent_alive_after_first_step=a.people[old].alive,
                      due=a.pending_removals.get(0), children_in_fixture=children if mode != "no_children" else ())
        for w in (a, b):
            w.set_actions([dict(rebate=0, divert=False, divert_actor=old) for _ in range(3)])
            w.step()
        row_a = next(o for o in a.executive_openings() if o.effective_tick == 2 and o.group == 0)
        row_b = next(o for o in b.executive_openings() if o.effective_tick == 2 and o.group == 0)
        receipt = next(o for o in b.vacancy_selections() if o.opening == 2 and o.group == 0)
        assert row_a.exit_evidence() is row_b.exit_evidence()
        outcomes = dict(original=asdict(row_a), priority=asdict(row_b),
                        old_office_end=row_a.exit_evidence().name)
        cases[mode] = dict(inputs=inputs, outcomes=outcomes, selection=asdict(receipt))
    return cases


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
