"""Verify published totals and reconstruct risk sets from post-meal persons."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from validation.succession_exit_mortality.assay import LAWS
from validation.v17_mechanisms.common_fixture import make_world

RAW_SEEDS = (100, 115)


def check(r):
    old = json.loads((Path(__file__).parent.parent / "succession_exit_holdout/report.json").read_text())
    assert r["meal_ticks"] == [1, 47] and r["last_observed_opening"] == 48 and r["denominator"] == 64
    for row, prior in zip(r["rows"], old["rows"], strict=True):
        assert row["seed"] == prior["seed"]
        for law, arms in row["laws"].items():
            for arm, cell in arms.items():
                p = prior["matrix"][f"{law}_open"][arm]
                assert cell["deaths"] == p["death"] and cell["departures"] == p["departure"]
                assert cell["deaths"] == cell["starvation_deaths"] + cell["age_events"]
                assert cell["occupied_meal_slots"] == cell["starvation_deaths"] + cell["age_risk_slots"]
                assert cell["age_risk_slots"] == sum(a["at_risk"] for a in cell["profile"])
                assert cell["age_events"] == sum(a["triggers"] for a in cell["profile"])
                assert cell["hazard_weight"] == sum(a["at_risk"] * a["hazard_numerator"]
                                                    for a in cell["profile"])
                for a in cell["profile"]:
                    age = a["age"]
                    h = int(age >= 24) * 64 if law == "fixed" else min(4, max(0, age-22)) * 16
                    assert a["hazard_numerator"] == h
                    assert 0 <= a["triggers"] <= a["at_risk"]
                    assert h != 0 or a["triggers"] == 0
                    assert h != 64 or a["triggers"] == a["at_risk"]
    for law, arms in r["totals"].items():
        for arm, cell in arms.items():
            assert all(v == sum(s["laws"][law][arm][k] for s in r["rows"]) for k,v in cell.items())
        r0, c = (arms[a] for a in ("rotation", "priority"))
        d = r["contrasts"][law]
        assert d["total_deaths"] == 64 * (c["deaths"]-r0["deaths"])
        assert d["total_deaths"] == d["age_weight"] + d["age_residual"] + d["starvation"]


def replay(seed, law, cls, cell):
    # Do not hook the death operator; reconstruct its exact input age from the
    # completed step and verify the separate key/threshold on each incumbent.
    w, _ = make_world(seed, .5, exit_enabled=True, horizon=48, world_class=cls)
    w.mortality_seed, w.synthetic_deaths = seed, {}
    risk, events = Counter(), Counter()
    starve = slots = 0
    for tick in range(1, 48):
        w.step()
        for pid in w.executives:
            if pid is None:
                continue
            slots += 1
            p = w.people[pid]
            if p.hunger >= 3:
                assert not p.alive
                starve += 1
                continue
            risk[p.age] += 1
            limit = 256 * (p.age >= 24) if law == "fixed" else 64 * min(4, max(0, p.age - 22))
            roll = sha256(b"succession-synthetic-age-v1:%d:%d:%d" % (seed,tick,pid)).digest()[0]
            assert (not p.alive) == (roll < limit)
            events[p.age] += not p.alive
    assert slots == cell["occupied_meal_slots"] and starve == cell["starvation_deaths"]
    assert dict(risk) == {p["age"]: p["at_risk"] for p in cell["profile"]}
    assert dict(events) == {p["age"]: p["triggers"] for p in cell["profile"]}


if __name__ == "__main__":
    r = json.loads(Path(__file__).with_name("report.json").read_text())
    check(r)
    for row in r["rows"]:
        if row["seed"] in RAW_SEEDS:
            for law, classes in LAWS.items():
                for arm, cls in zip(("rotation","priority"), classes, strict=True):
                    replay(row["seed"], law, cls, row["laws"][law][arm])
    print("Exact risk-set accounting verified for eight replays and all prior open controls.")
