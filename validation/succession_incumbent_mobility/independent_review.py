"""Replay a raw executive fixture without the production ablation subclass."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld
from validation.v17_mechanisms.common_fixture import make_world


def check(report, ordinary):
    assert report["steps"] == 48
    assert [r["seed"] for r in report["rows"]] == list(range(100,116))
    for law,t in report["totals"].items():
        p = ordinary["totals"][law]
        assert t["closed_gap"] == p["closed"]["gap"]
        assert t["ordinary_open_gap"] == p["open"]["gap"]
        for arm in ("rotation","priority"):
            cells = [r["laws"][law][arm] for r in report["rows"]]
            assert all(a["office_ends"] == a["death"] and a["departure"] == 0 for a in cells)
            assert all(a["screened_route_attempts"] >= a["screened_household_phases"] for a in cells)
            assert all(a["person_moves"] >= a["household_moves"] for a in cells)
            assert all(value == sum(a[k] for a in cells) for k,value in t[arm].items())
        assert t["gap"]["total"] == t["rotation"]["office_ends"] - t["priority"]["office_ends"]
        assert t["filtered_minus_open"]["total"] == t["gap"]["total"] - t["ordinary_open_gap"]["total"]


def choose_child(world, previous, candidates):
    if previous is not None and not world.people[previous].alive:
        eligible = [world.people[i] for i in candidates if previous in world.people[i].parents]
        if eligible:
            return max(eligible, key=lambda p: (p.age, -p.pid)).pid
    return None


def replay(seed, law, arm):
    vetoes = Counter()
    screened = set()

    class Raw(InstitutionalMechanismWorld):
        def _age_mortality(self, person):
            if law == "fixed":
                return person.age >= 24
            digest = sha256(f"succession-synthetic-age-v1:{seed}:{self.tick}:{person.pid}".encode())
            return digest.digest()[0] // 64 < min(4, max(0, person.age-22))

        def _select_executive_replacement(self, group, previous, candidates, upcoming_tick):
            child = choose_child(self,previous,candidates) if arm == "priority" else None
            if child is not None:
                return child
            return super()._select_executive_replacement(group,previous,candidates,upcoming_tick)

        def apply_migration(self, household, destination, require_advantage=True):
            if any(member is not None and member in household for member in self.executives):
                vetoes["screened_route_attempts"] += 1
                screened.add((self.tick, tuple(household)))
                return {"accepted": False}
            return super().apply_migration(household,destination,require_advantage)

    w,_ = make_world(seed, .5, horizon=48, exit_enabled=True, world_class=Raw)
    for _ in range(48):
        incumbents = {p for p in w.executives if p is not None and w.people[p].alive}
        n = len(w.mechanism_events)
        w.step()
        for e in w.mechanism_events[n:]:
            if e["event"] == "executive_transition" and e["old"] is not None and e["new"] != e["old"]:
                assert e["old"] not in incumbents
                vetoes["office_ends"] += 1
            if e["event"] == "migration_committed":
                assert all(p not in w.executives for p in e["household"])
                vetoes["household_moves"] += 1
                vetoes["person_moves"] += len(e["household"])
    vetoes["screened_household_phases"] = len(screened)
    return vetoes


if __name__ == "__main__":
    folder = Path(__file__).parent
    r = json.loads((folder / "report.json").read_text())
    old = json.loads((folder.parent / "succession_exit_holdout/report.json").read_text())
    check(r, old)
    for seed in (100,115):
        row = next(x for x in r["rows"] if x["seed"] == seed)
        for law, arms in row["laws"].items():
            for arm, receipt in arms.items():
                counts = replay(seed,law,arm)
                assert all(receipt[k] == counts[k] for k in ("office_ends","household_moves","person_moves",
                           "screened_route_attempts","screened_household_phases"))
    print("Exact totals and eight raw mobility-ablation worlds verified.")
