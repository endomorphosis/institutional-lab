"""Audit receipts and replay two preselected seeds in a raw engine subclass."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld
from validation.v17_mechanisms.common_fixture import make_world

REPLAY_SEEDS = (0, 7)


def check_receipts(report):
    near = json.loads((Path(__file__).parent.parent / "succession_near_cap/report.json").read_text())
    assert report["steps"] == 48
    for row, old in zip(report["rows"], near["results"], strict=True):
        assert row["seed"] == old["seed"]
        for law, prior in (("fixed", "fixed_cap"), ("near", "near_cap")):
            for variant in ("closed", "open"):
                for arm in ("rotation", "priority"):
                    r = row["matrix"][f"{law}_{variant}"][arm]
                    assert r["office_ends"] == r["death"] + r["departure"]
                    assert r["departure"] == len(r["prior_phase_departures"])
                    assert r["death_child_selected"] <= r["death_with_eligible_child"] <= r["death"]
                    assert r["death_with_prior_phase_exit"] + r["departure"] <= r["person_moves"]
                    assert r["household_moves"] <= r["person_moves"]
                    if variant == "closed":
                        assert not r["person_moves"]
                        p = old[prior]["child_priority" if arm == "priority" else arm]
                        assert r["office_ends"] == p["cumulative"]["48"]
                        for k in ("final_living", "living_person_snapshots", "living_office_snapshots"):
                            assert r[k] == p[k]
    for key, cell in report["pooled"].items():
        for arm in ("rotation", "priority"):
            for field, count in cell[arm].items():
                assert count == sum(r["matrix"][key][arm][field] for r in report["rows"])


def replay(seed, near, enabled, prioritize):
    class Raw(InstitutionalMechanismWorld):
        def _age_mortality(self, person):
            if not near:
                return super()._age_mortality(person)
            limit = max(0, min(4, person.age - 22))
            roll = sha256(f"succession-synthetic-age-v1:{seed}:{self.tick}:{person.pid}".encode()).digest()[0] // 64
            return roll < limit

        def _select_executive_replacement(self, group, previous, candidates, upcoming_tick):
            if previous is not None and not self.people[previous].alive and prioritize:
                children = [self.people[pid] for pid in candidates if previous in self.people[pid].parents]
                if children:
                    return sorted(children, key=lambda p: (-p.age, p.pid))[0].pid
            return super()._select_executive_replacement(group, previous, candidates, upcoming_tick)

    w, _ = make_world(seed, .5, horizon=48, exit_enabled=enabled, world_class=Raw)
    counts = Counter()
    departures = []
    for tick in range(1, 49):
        before = {g: (pid, w.people[pid].alive, w.people[pid].group)
                  for g, pid in enumerate(w.executives) if pid is not None}
        n = len(w.mechanism_events)
        w.step()
        for e in w.mechanism_events[n:]:
            if e["event"] == "migration_committed":
                counts["household_moves"] += 1
                counts["person_moves"] += len(e["household"])
                counts["movement_food"] += e["food_cost"]
            if e["event"] == "executive_transition" and e["old"] is not None and e["new"] != e["old"]:
                g = e["group"]
                pid, alive, residence = before[g]
                assert pid == e["old"] and tick == e["effective_tick"]
                counts["office_ends"] += 1
                if not alive:
                    counts["death"] += 1
                else:
                    assert g != residence
                    counts["departure"] += 1
                    departures.append(dict(opening=tick, incumbent=pid, origin=g, destination=residence))
    return counts, departures


if __name__ == "__main__":
    receipt = json.loads(Path(__file__).with_name("report.json").read_text())
    check_receipts(receipt)
    for row in receipt["rows"]:
        if row["seed"] in REPLAY_SEEDS:
            for key, cell in row["matrix"].items():
                for arm in ("rotation", "priority"):
                    counts, departures = replay(row["seed"], key.startswith("near"),
                                                key.endswith("open"), arm == "priority")
                    for field in ("office_ends", "death", "departure", "household_moves",
                                  "person_moves", "movement_food"):
                        assert cell[arm][field] == counts[field]
                    assert cell[arm]["prior_phase_departures"] == departures
    print("Closed controls, pooled arithmetic and raw replay of 16 worlds verified.")
