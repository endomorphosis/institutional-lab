"""Replay without the near-cap fixture subclasses or handover observer."""

from hashlib import sha256
import json
from pathlib import Path

from empirical.succession.vacancy_policy import ChildPriorityWorld
from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld
from validation.v17_mechanisms.common_fixture import make_world


def check(seeds=None):
    report = json.loads(Path(__file__).with_name("report.json").read_text())
    parent = json.loads((Path(__file__).parent.parent / "succession_horizon/report.json").read_text())
    for row, old in zip(report["results"], parent["results"], strict=True):
        seed = row["seed"]
        assert seed == old["seed"]
        if seeds is not None and seed not in seeds:
            continue
        for regime in ("fixed_cap", "near_cap"):
            for arm, engine in (("rotation", InstitutionalMechanismWorld),
                                ("child_priority", ChildPriorityWorld)):
                deaths = {}

                class Replay(engine):
                    def _age_mortality(self, person):
                        if regime == "fixed_cap":
                            return super()._age_mortality(person)
                        age = person.age
                        limit = min(4, max(0, age - 22))
                        roll = sha256(b"succession-synthetic-age-v1:%d:%d:%d" %
                                      (seed, self.tick, person.pid)).digest()[0] // 64
                        if roll < limit:
                            deaths[self.tick, person.pid] = age
                        return roll < limit

                w, _ = make_world(seed=seed, probability=.5, horizon=48, world_class=Replay)
                heads = offices = 0
                for _ in range(48):
                    w.step()
                    heads += sum(p.alive for p in w.people.values())
                    living_ids = {p.pid for p in w.living()}
                    offices += len(living_ids.intersection(w.executives))
                receipt = row[regime][arm]
                assert receipt["living_person_snapshots"] == heads
                assert receipt["living_office_snapshots"] == offices
                assert receipt["final_living"] == len(living_ids)
                events = [(ev["effective_tick"], ev["group"], ev["old"], ev["new"])
                          for ev in w.mechanism_events if ev["event"] == "executive_transition"
                          and ev["old"] is not None and ev["old"] != ev["new"]]
                for cut, ends in receipt["cumulative"].items():
                    assert ends == sum(e[0] <= int(cut) for e in events)
                    if regime == "fixed_cap":
                        assert ends == old["arms"][arm]["cuts"][cut]["ends"]
                if regime == "fixed_cap":
                    assert receipt["final_living"] == old["arms"][arm]["cuts"]["48"]["living"]
                    continue
                assert receipt["age_rule_population_deaths"] == len(deaths)
                assert events == [tuple(h[k] for k in ("tick", "group", "former", "successor"))
                                  for h in receipt["changes"]]
                for h in receipt["changes"]:
                    age = deaths.get((h["tick"]-1, h["former"]))
                    assert age is None or age == h["death_age"]
                    cause = ("starvation_first" if age is None else
                             "synthetic_age_draw" if age < 26 else "synthetic_terminal_cap")
                    assert cause == h["trigger"]
    print("Verified living exposure, opening totals, and causes against raw engine replays.")


if __name__ == "__main__":
    check()
