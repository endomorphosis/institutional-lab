"""Audit cumulative counts on the base engine without the horizon observer."""

from collections import Counter
import json
from pathlib import Path

from empirical.succession.vacancy_policy import ChildPriorityWorld
from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld
from validation.succession_age_match.independent_review import RawMatchWorld
from validation.v17_mechanisms.common_fixture import make_world

CLASSES = dict(rotation=InstitutionalMechanismWorld, child_priority=ChildPriorityWorld,
               same_age_nonchild=RawMatchWorld)


def audit_report():
    data = json.loads(Path(__file__).with_name("report.json").read_text())
    assert data["cutoffs"] == [20, 24, 30, 36, 42, 48]
    assert [r["seed"] for r in data["results"]] == list(range(8))
    previous = dict.fromkeys(CLASSES, 0)
    for t in map(str, data["cutoffs"]):
        new = {}
        for arm in CLASSES:
            rows = [r["arms"][arm]["cuts"][t] for r in data["results"]]
            new[arm] = sum(r["ends"] for r in rows)
            assert new[arm] >= previous[arm]
            assert all(0 <= r["age_only"] <= r["ends"] and
                       0 <= r["vacant_slots"] + r["dead_pending_slots"] <= 3 for r in rows)
        assert new == data["pooled_ends"][t]
        previous = new
    return data


def replay(seed=0):
    data = audit_report()
    row = data["results"][seed]
    for name, cls in CLASSES.items():
        world, _ = make_world(seed=seed, probability=.5, horizon=max(data["cutoffs"]), world_class=cls)
        seen = 0
        counts = Counter()
        deaths = set()
        for tick in range(1, max(data["cutoffs"]) + 1):
            living = {p.pid for p in world.living()}
            old = list(world.executives)
            world.step()
            events = world.mechanism_events
            transitions = {(e["group"], e["old"], e["new"]) for e in events[seen:]
                           if e["event"] == "executive_transition"}
            seen = len(events)
            for group, (former, successor) in enumerate(zip(old, world.executives, strict=True)):
                if former is None or former == successor:
                    continue
                assert (group, former, successor) in transitions
                counts["ends"] += 1
                counts["child_appointments"] += (successor is not None and
                                                  former in world.people[successor].parents)
                former_person = world.people[former]
                counts["age_only"] += (former in deaths and former_person.hunger < 3 and
                                       former_person.age >= world.config.maximum_age)
            survivors = {p.pid for p in world.living()}
            deaths = living - survivors
            if tick in data["cutoffs"]:
                expected = dict(counts, living=len(survivors),
                                vacant_slots=world.executives.count(None),
                                dead_pending_slots=sum(p is not None and p not in survivors
                                                       for p in world.executives))
                assert expected == row["arms"][name]["cuts"][str(tick)], (seed, name, tick)
    print(f"Raw seed {seed}: all arms and cutoffs agree.")


if __name__ == "__main__":
    replay()
