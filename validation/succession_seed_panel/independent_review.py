"""Audit article totals and replay seed zero through the original engine classes."""
import json
from pathlib import Path

from empirical.succession.vacancy_policy import ChildPriorityWorld
from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld
from validation.v17_mechanisms.common_fixture import make_world


def check():
    report = json.loads(Path(__file__).with_name("report.json").read_text())
    trajectories = report["trajectories"]
    assert [r["seed"] for r in trajectories] == list(range(8))
    assert all(1 <= r["first_selector_divergence"] <= report["steps"] for r in trajectories)
    for arm in report["summary"]:
        all_events = [h for r in trajectories for h in r["arms"][arm]["events"]]
        assert report["summary"][arm] == dict(
            ends=len(all_events), direct_child=sum(h["direct_child"] is True for h in all_events),
            child_option=sum(bool(h["eligible_children"]) for h in all_events),
            empty_successor=sum(h["successor"] is None for h in all_events))
        assert all(h["end"] == "DEATH" and h["meal_death"]["age_limit_reached"] and
                   not h["meal_death"]["starvation_threshold_reached"] for h in all_events)
        assert sum(h["successor_opening_age"] for h in all_events) == (
            815 if arm == "rotation" else 408)
    for name, cls in (("rotation", InstitutionalMechanismWorld), ("child_priority", ChildPriorityWorld)):
        w, _ = make_world(seed=0, probability=.5, horizon=report["steps"], world_class=cls)
        ages = {}
        for _ in range(report["steps"]):
            before = {p.pid:p.age for p in w.living()}
            w.step()
            for group, pid in enumerate(w.executives):
                ages[w.tick, group] = before.get(pid)
        actual = [(e["effective_tick"],e["group"],e["old"],e["new"],
                   ages[e["effective_tick"],e["group"]]) for e in w.mechanism_events
                  if e["event"] == "executive_transition" and e["old"] is not None and e["old"] != e["new"]]
        target = trajectories[0]["arms"][name]
        assert actual == [tuple(h[k] for k in ("opening","group","former","successor","successor_opening_age"))
                          for h in target["events"]]
        assert len(w.living()) == target["final_living"]
    print("Raw seed-zero replay and all eight-pair totals agree.")


if __name__ == "__main__":
    check()
