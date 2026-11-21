"""Independently replay the hash-threshold fixture, bypassing the observer."""
from hashlib import sha256
import json
from pathlib import Path

from empirical.succession.vacancy_policy import ChildPriorityWorld
from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld
from validation.v17_mechanisms.common_fixture import make_world


def rerun(seed=0):
    report = json.loads(Path(__file__).with_name("report.json").read_text())
    for name, cls in (("rotation", InstitutionalMechanismWorld), ("child_priority", ChildPriorityWorld)):
        deaths = set()

        class RawAgeWorld(cls):
            def _age_mortality(self, person):
                a = person.age
                limit = 0 if a < 4 else 4 if a < 12 else 16 if a < 20 else 64 if a < 28 else 128 if a < 32 else 256
                value = sha256(b"succession-synthetic-age-v1:%d:%d:%d" %
                               (seed, self.tick, person.pid)).digest()[0]
                if value < limit:
                    deaths.add((self.tick, person.pid, a))
                return value < limit

        w, _ = make_world(seed=seed, probability=.5, horizon=48, world_class=RawAgeWorld)
        for _ in range(48):
            w.step()
        receipt = report["results"][seed]["arms"][name]
        relevant = [e for e in w.mechanism_events if e["event"] == "executive_transition"
                    and e["old"] is not None and e["old"] != e["new"]]
        raw = [(e["effective_tick"], e["group"], e["old"], e["new"]) for e in relevant]
        assert raw == [tuple(h[k] for k in ("tick", "group", "former", "successor"))
                       for h in receipt["changes"]]
        for h in receipt["changes"]:
            first = (h["tick"] - 1, h["former"], h["death_age"]) in deaths
            cause = ("starvation_first" if not first else "synthetic_terminal_cap"
                     if h["death_age"] >= 32 else "synthetic_age_draw")
            assert cause == h["trigger"]
        assert receipt["age_rule_population_deaths"] == len(deaths)
        assert receipt["final_living"] == len(w.living())
    print(f"Raw replay and death trigger check passed for seed {seed}.")


if __name__ == "__main__":
    rerun()
