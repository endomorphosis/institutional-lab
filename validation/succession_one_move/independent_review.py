"""Independently classify raw openings and verify one-phase route scope."""

from collections import Counter
import json
from pathlib import Path

from validation.succession_near_cap.assay import NearChild, NearRotation
from validation.v17_mechanisms.common_fixture import make_world


def check(r, old):
    assert r["follow_up_openings"] == 8
    for row in r["rows"]:
        source = old["rows"][row["seed"]]["matrix"]["near_open"]
        assert row["target"] == source[row["arm"]]["prior_phase_departures"][0]
        assert row["target"]["incumbent"] in row["household"] and row["vetoed_routes"] > 0
        assert row["ordinary"]["next_end"] == "DEPARTURE"
        assert row["veto"]["next_end"] is None
        assert row["veto"]["next_incumbent"] == row["target"]["incumbent"]


def replay(row, veto):
    target, seed = row["target"],row["seed"]
    site, start, pid = (target[k] for k in ("origin","opening","incumbent"))
    parent = NearChild if row["arm"] == "priority" else NearRotation
    hits = []

    class Raw(parent):
        def apply_migration(self, household, destination, require_advantage=True):
            if veto and self.tick + 1 == start and any(p == pid for p in household):
                hits.append((self.tick,destination))
                return {"accepted": False}
            return super().apply_migration(household,destination,require_advantage)

    w,_ = make_world(seed,.5,horizon=48,exit_enabled=True,world_class=Raw)
    w.mortality_seed,w.synthetic_deaths = seed,{}
    counts, focal = Counter(),Counter()
    first = None
    for i in range(1,start+9):
        previous = [(p, None if p is None else w.people[p].alive,
                     None if p is None else w.people[p].group) for p in w.executives]
        w.step()
        if i == start:
            first = w.executives[site]
        if i < start:
            continue
        for g,(before,alive,home) in enumerate(previous):
            if before is None or before == w.executives[g]:
                continue
            kind = "DEATH" if not alive else "DEPARTURE"
            assert not alive or home != g
            counts[kind] += 1
            if g == site:
                focal[kind] += 1
    out = row["veto" if veto else "ordinary"]
    assert len(hits) == (row["vetoed_routes"] if veto else 0)
    assert first == out["next_incumbent"]
    assert dict(counts) == out["all_ends"] and dict(focal) == out["focal_ends"]


if __name__ == "__main__":
    d = Path(__file__).parent
    r = json.loads((d/"report.json").read_text())
    old = json.loads((d.parent/"succession_exit_mortality/report.json").read_text())
    check(r,old)
    for row in r["rows"]:
        if row["seed"] in (0,7):
            for veto in (False,True):
                replay(row,veto)
    print("All target links and eight independent raw opening replays verified.")
