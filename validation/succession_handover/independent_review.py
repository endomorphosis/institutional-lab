"""Reconstruct the three handovers from raw uninstrumented state and receipts."""
import json
from pathlib import Path

from empirical.succession.vacancy_policy import ChildPriorityWorld
from validation.succession_vacancy_policy.assay import fixture


def check():
    report = json.loads(Path(__file__).with_name("report.json").read_text())
    for mode, row in report.items():
        w, old, _ = fixture(ChildPriorityWorld, mode)
        assert w.people[old].alive
        w.step()
        dead = not w.people[old].alive
        away = w.people[old].group != 0
        age = w.people[old].age
        hunger = w.people[old].hunger
        assert not away
        eligible_children = [p.pid for p in w.living(group=0, adult=True)
                             if w._eligible(p) and p.pid != old and old in p.parents]
        w.set_actions([dict(rebate=0, divert=False, divert_actor=old) for _ in range(3)])
        w.step()
        event = next(e for e in w.mechanism_events if e["event"] == "executive_transition"
                     and e["group"] == 0 and e["effective_tick"] == 2)
        assert event["old"] == old
        successor = event["new"]
        cause = "DEATH" if dead else "FUNDED_REMOVAL"
        assert event["reason"] == ("vacancy" if dead else "funded_detection_removal")
        assert row["receipt"] == dict(
            opening=2, group=0, former=old, successor=successor, end=cause,
            direct_child=old in w.people[successor].parents, eligible_children=sorted(eligible_children),
            meal_death=dict(tick=1, group=0, person=old,
                            age_limit_reached=age >= w.config.maximum_age,
                            starvation_threshold_reached=hunger >= 3) if dead else None)
        assert row["baseline_report_and_rng_parity"] == [True, True]
    print("Uninstrumented transition and threshold state independently match all three handovers.")


if __name__ == "__main__":
    check()
