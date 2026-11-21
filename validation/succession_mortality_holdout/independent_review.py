"""Cross-check summaries for all seeds and separately replay four raw fixtures."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from empirical.succession.vacancy_policy import ChildPriorityWorld
from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld
from validation.v17_mechanisms.common_fixture import make_world

RAW_SEEDS = (100, 105, 110, 115)


def check_arithmetic(receipt):
    rows = receipt["rows"]
    assert [r["seed"] for r in rows] == list(range(100, 116))
    assert receipt["primary_cutoff"] == 48
    pairs = []
    for row, pair in zip(rows, receipt["pairs"], strict=True):
        f, n = (row["rules"][k] for k in ("fixed_cap", "near_cap"))
        gap = lambda v: v["rotation"]["ends"] - v["child_priority"]["ends"]
        pairs.append((gap(f), gap(n), gap(f) - gap(n)))
        assert pair == dict(seed=row["seed"], fixed_cap=gap(f),
                            near_cap=gap(n), attenuation=gap(f) - gap(n))
    for key, counts in zip(("fixed_cap", "near_cap", "attenuation"), zip(*pairs), strict=True):
        signs = Counter((n > 0) - (n < 0) for n in counts)
        loo = [sum(counts[:i] + counts[i+1:]) for i in range(len(counts))]
        assert receipt["distributions"][key] == dict(pooled=sum(counts), positive=signs[1],
                                                      negative=signs[-1], ties=signs[0],
                                                      leave_one_out=[min(loo), max(loo)])
    for rule in ("fixed_cap", "near_cap"):
        for arm in ("child_priority", "rotation"):
            expected = Counter()
            for row in rows:
                expected.update(row["rules"][rule][arm])
            assert receipt["totals"][rule][arm] == dict(expected)
    for arm in ("child_priority", "rotation"):
        f, n = (receipt["totals"][k][arm] for k in ("fixed_cap", "near_cap"))
        assert receipt["screen"][arm] == dict(
            extinct_seeds=[r["seed"] for r in rows if r["rules"]["near_cap"][arm]["final_living"] == 0],
            final_headcount=n["final_living"] / f["final_living"] >= .8,
            living_exposure=n["living_person_snapshots"] / f["living_person_snapshots"] >= .8)


def replay(row):
    seed = row["seed"]
    setup = []
    for rule in ("fixed_cap", "near_cap"):
        for arm, cls in (("rotation", InstitutionalMechanismWorld),
                         ("child_priority", ChildPriorityWorld)):
            class Raw(cls):
                def _age_mortality(self, person):
                    if rule == "fixed_cap":
                        return super()._age_mortality(person)
                    limit = {23: 64, 24: 128, 25: 192}.get(person.age, 256 if person.age >= 26 else 0)
                    key = b"succession-synthetic-age-v1:%d:%d:%d" % (seed, self.tick, person.pid)
                    return sha256(key).digest()[0] < limit

            w, initial = make_world(seed, probability=.5, horizon=48, world_class=Raw)
            setup.append((initial, w.report()))
            living = occupied = 0
            for _ in range(48):
                w.step()
                alive = {pid for pid, p in w.people.items() if p.alive}
                living += len(alive)
                occupied += sum(x in alive for x in w.executives)
            ends = sum(ev["event"] == "executive_transition" and ev["old"] is not None
                       and ev["old"] != ev["new"] for ev in w.mechanism_events)
            assert row["rules"][rule][arm] == dict(ends=ends, final_living=len(alive),
                                                  living_person_snapshots=living,
                                                  living_office_snapshots=occupied)
    assert all(pair == setup[0] for pair in setup)


if __name__ == "__main__":
    receipt = json.loads(Path(__file__).with_name("report.json").read_text())
    check_arithmetic(receipt)
    for row in receipt["rows"]:
        if row["seed"] in RAW_SEEDS:
            replay(row)
    print("All summary arithmetic and 16 raw holdout worlds verified.")
