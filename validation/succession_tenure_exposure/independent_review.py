"""Check the old age histogram and reconstruct post-meal spells independently."""

from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

from validation.succession_near_cap.assay import NearChild, NearRotation
from validation.v17_mechanisms.common_fixture import make_world

SEEDS = (100, 115)


def read(name):
    return json.loads((Path(__file__).parent.parent / name / "report.json").read_text())


def check(receipt):
    prior = read("succession_office_exposure")
    for row, old in zip(receipt["rows"], prior["rows"], strict=True):
        assert row["seed"] == old["seed"]
        for arm in ("rotation", "priority"):
            raw = Counter()
            for duration, entry_age, count in row["tables"][arm]:
                assert duration > 0 and entry_age >= 0 and count > 0
                raw[duration+entry_age] += count
            assert dict(raw) == {x["age"]: x["at_risk"] for x in old["laws"]["near"][arm]["profile"]}
    record = receipt["accounting"]
    expected = [prior["totals"]["near"][arm]["hazard_weight"] for arm in ("rotation","priority")]
    assert record["weights"] == expected
    assert sum(Fraction(record[k]) for k in ("duration_weight","age_at_entry_weight")) == expected[1]-expected[0]


def replay(row):
    runs = []
    for arm, cls in (("rotation", NearRotation), ("priority", NearChild)):
        w, _ = make_world(row["seed"], .5, exit_enabled=True, horizon=48, world_class=cls)
        w.mortality_seed, w.synthetic_deaths = row["seed"], {}
        snapshots = []
        tenure = [0,0,0]
        raw = Counter()
        for tick in range(1,49):
            before = tuple(w.executives)
            w.step()
            ages = []
            for g,pid in enumerate(w.executives):
                if pid is None:
                    tenure[g] = 0
                    ages.append(None)
                    continue
                tenure[g] = tenure[g]+1 if before[g] == pid else 1
                p = w.people[pid]
                if p.hunger < 3 and tick < 48:
                    raw[tenure[g], p.age-tenure[g]] += 1
                ages.append([pid,p.age-1])
            snapshots.append(ages)
        assert row["tables"][arm] == [[i,j,v] for (i,j),v in sorted(raw.items())]
        runs.append(snapshots)
    first = next((i for i,(r,c) in enumerate(zip(*runs, strict=True),1)
                  if [x[0] if x else None for x in r] != [x[0] if x else None for x in c]), None)
    if first is None:
        assert row["first_divergence"] is None
    else:
        stored = row["first_divergence"]
        assert stored["tick"] == first
        assert [(d["group"], d["rotation"], d["priority"]) for d in stored["changed"]] == [
            (g,r,c) for g,(r,c) in enumerate(zip(runs[0][first-1], runs[1][first-1], strict=True))
            if r != c]


if __name__ == "__main__":
    r = read("succession_tenure_exposure")
    check(r)
    for row in r["rows"]:
        if row["seed"] in SEEDS:
            replay(row)
    print("All age projections and four observer-free appointment replays verified.")
