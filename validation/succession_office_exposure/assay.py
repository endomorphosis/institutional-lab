"""Decompose recorded office deaths over exact pre-draw risk-set exposures."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json

from validation.succession_exit_holdout.assay import SEEDS
from validation.succession_exit_mortality.assay import ARMS, LAWS, outcomes
from validation.succession_near_cap.assay import hazard
from validation.v17_mechanisms.common_fixture import make_world

STEPS = 48
DENOMINATOR = 64


def exposure(seed, law, cls):
    class Trace(cls):
        def _age_mortality(self, person):
            dies = super()._age_mortality(person)
            if self.tick < STEPS and person.pid in self.executives:
                assert person.group == self.executives.index(person.pid)
                self.exposed[person.age] += 1
                if dies:
                    self.triggers[person.age] += 1
                    self.age_deaths.add((self.tick, person.pid))
            return dies

    w, _ = make_world(seed, .5, exit_enabled=True, horizon=STEPS, world_class=Trace)
    w.mortality_seed, w.synthetic_deaths = seed, {}
    w.exposed, w.triggers, w.age_deaths = Counter(), Counter(), set()
    started = 0
    for _ in range(STEPS):
        w.step()
        if w.tick < STEPS:
            started += sum(pid is not None for pid in w.executives)
    observed = outcomes(w)
    for o in w.executive_openings():
        reason = o.exit_evidence()
        if reason is not None and reason.name == "DEATH":
            key = (o.effective_tick - 1, o.previous)
            assert key in w.age_deaths or w.people[o.previous].hunger >= 3
    rate = hazard if law == "near" else lambda age: DENOMINATOR * (age >= w.config.maximum_age)
    profile = [{"age": a, "at_risk": n, "triggers": w.triggers[a], "hazard_numerator": rate(a)}
               for a, n in sorted(w.exposed.items())]
    counts = dict(occupied_meal_slots=started, age_risk_slots=sum(w.exposed.values()),
                  age_events=sum(w.triggers.values()), deaths=observed["death"],
                  departures=observed["departure"],
                  hazard_weight=sum(p["at_risk"] * p["hazard_numerator"] for p in profile))
    counts["starvation_deaths"] = counts["deaths"] - counts["age_events"]
    assert counts["occupied_meal_slots"] - counts["age_risk_slots"] == counts["starvation_deaths"]
    return dict(**counts, profile=profile)


def trial(seed):
    return dict(seed=seed, laws={law: {arm: exposure(seed, law, cls)
                                      for arm, cls in zip(ARMS, classes, strict=True)}
                                for law, classes in LAWS.items()})


def summarize(rows):
    assert tuple(r["seed"] for r in rows) == SEEDS
    totals = {}
    contrasts = {}
    for law in LAWS:
        totals[law] = {}
        for arm in ARMS:
            cells = [r["laws"][law][arm] for r in rows]
            totals[law][arm] = {k: sum(c[k] for c in cells) for k in cells[0] if k != "profile"}
        r, c = (totals[law][a] for a in ARMS)
        expected = c["hazard_weight"] - r["hazard_weight"]
        age = DENOMINATOR * (c["age_events"] - r["age_events"])
        starve = DENOMINATOR * (c["starvation_deaths"] - r["starvation_deaths"])
        contrasts[law] = dict(age_weight=expected, age_residual=age-expected,
                              starvation=starve, total_deaths=age+starve)
    return dict(rows=rows, totals=totals, contrasts=contrasts, denominator=DENOMINATOR,
                meal_ticks=[1, STEPS-1], last_observed_opening=STEPS,
                scope="descriptive age-risk accounting on realized open paths")


def evaluate():
    with ProcessPoolExecutor(max_workers=4) as pool:
        return summarize(list(pool.map(trial, SEEDS)))


def render(report):
    # Keep age bins readable and avoid expanding each scalar onto its own line.
    parts = [json.dumps(row, sort_keys=True, separators=(",", ":")) for row in report["rows"]]
    header = json.dumps({k: v for k, v in report.items() if k != "rows"}, indent=2, sort_keys=True)
    return header[:-2] + ',\n  "rows": [\n    ' + ",\n    ".join(parts) + "\n  ]\n}"


if __name__ == "__main__":
    print(render(evaluate()))
