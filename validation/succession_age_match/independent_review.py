"""Check common-risk-set choices and replay a raw nonchild trajectory."""
import json
from pathlib import Path

from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld
from validation.v17_mechanisms.common_fixture import make_world


class RawMatchWorld(InstitutionalMechanismWorld):
    def _select_executive_replacement(self, group, previous, candidates, upcoming_tick):
        if previous is not None and not self.people[previous].alive:
            relatedness = [(self.people[p].age, p, previous in self.people[p].parents)
                           for p in candidates]
            child_ages = [age for age, _, child in relatedness if child]
            if child_ages:
                alternatives = [p for age, p, child in relatedness if not child and age == max(child_ages)]
                if alternatives:
                    return min(alternatives)
        return super()._select_executive_replacement(group, previous, candidates, upcoming_tick)


def audit_report():
    data = Path(__file__).with_name("report.json")
    panel = json.loads(data.read_text())
    original = json.loads((data.parent.parent / "succession_seed_panel/report.json").read_text())
    assert [r["seed"] for r in panel["trajectories"]] == original["seeds"]
    assert panel["steps"] == original["steps"]
    n_changed = n_matched = 0
    for row, paired in zip(panel["trajectories"], original["trajectories"], strict=True):
        assert row["first_divergence"]["tick"] == paired["first_selector_divergence"]
        for o in row["first_divergence"]["openings"]:
            ages = {int(p): age for p, age in o["roster"].items()}
            children = sorted(o["children"], key=lambda p: (ages[p], -p), reverse=True)
            age_peers = (sorted(p for p in ages.keys() - set(children) if ages[p] == ages[children[0]])
                         if children else [])
            assert o["oldest_child"] == (children or [None])[0]
            assert o["same_age_nonchildren"] == age_peers
            rot = (sorted(ages)[(row["first_divergence"]["tick"] + o["group"]) % len(ages)]
                   if ages else None)
            assert o["choices"] == dict(rotation=rot, child_priority=(children or [rot])[0],
                                        same_age_nonchild=(age_peers or [rot])[0])
            if children and children[0] != rot:
                n_changed += 1
                n_matched += bool(age_peers)
        for arm in ("rotation", "child_priority"):
            old = paired["arms"][arm]
            new = row["arms"][arm]
            assert new["final_living"] == old["final_living"]
            assert [(h["opening"], h["group"], h["former"], h["successor"], h["age"], h["direct_child"])
                    for h in new["ends"]] == [
                        (h["opening"], h["group"], h["former"], h["successor"],
                         h["successor_opening_age"], h["direct_child"]) for h in old["events"]]
        assert all(h["direct_child"] is False for h in row["arms"]["same_age_nonchild"]["ends"]
                   if h["exact_match"])
    assert panel["first_divergence_support"] == dict(changed_child_choices=n_changed, exact_matches=n_matched)
    return panel


def replay(seed=0):
    panel = audit_report()
    world, _ = make_world(seed=seed, probability=.5, horizon=panel["steps"], world_class=RawMatchWorld)
    opening_age = {}
    for _ in range(panel["steps"]):
        old_ages = {p.pid: p.age for p in world.living()}
        world.step()
        for group, pid in enumerate(world.executives):
            opening_age[world.tick, group] = old_ages.get(pid)
    raw = [(e["effective_tick"], e["group"], e["old"], e["new"], opening_age[e["effective_tick"], e["group"]])
           for e in world.mechanism_events if e["event"] == "executive_transition"
           and e["old"] is not None and e["old"] != e["new"]]
    target = next(r for r in panel["trajectories"] if r["seed"] == seed)["arms"]["same_age_nonchild"]
    assert raw == [tuple(h[k] for k in ("opening", "group", "former", "successor", "age"))
                   for h in target["ends"]]
    assert len(world.living()) == target["final_living"]
    print(f"Raw seed {seed}, every shared opening, and both original arms agree.")


if __name__ == "__main__":
    replay()
