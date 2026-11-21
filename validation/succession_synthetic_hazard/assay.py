"""First synthetic soft-age-cap stress test in the actual succession engine."""

from hashlib import sha256
import json

from empirical.succession.vacancy_policy import ChildPriorityWorld
from institutional_lab.paired_exit_assay import _rng_states
from validation.succession_seed_panel.assay import SEEDS
from validation.v17_mechanisms.common_fixture import make_world

STEPS = 48
CUTOFFS = (24, 36, 48)
# Numerators out of 64, keyed by age immediately after increment.
BANDS = ((4, 0), (12, 1), (20, 4), (28, 16), (32, 32), (None, 64))


def hazard(age):
    return next(r for end, r in BANDS if end is None or age < end)


def draw(seed, tick, pid):
    key = f"succession-synthetic-age-v1:{seed}:{tick}:{pid}".encode("ascii")
    return sha256(key).digest()[0] >> 2


class Child(ChildPriorityWorld):
    def _age_mortality(self, person):
        threshold = hazard(person.age)
        event = draw(self.mortality_seed, self.tick, person.pid) < threshold
        if event:
            self.synthetic_deaths[self.tick, person.pid] = (person.age, threshold)
        return event


class Rotation(Child):
    def _child_priority_enabled(self):
        return False


def _outcome(w):
    changes = []
    for o in w.executive_openings():
        evidence = o.exit_evidence()
        if evidence is None:
            continue
        assert evidence.name == "DEATH"
        reason = w.synthetic_deaths.get((o.effective_tick - 1, o.previous))
        p = w.people[o.previous]
        if reason is None:
            assert p.hunger >= 3
            mechanism = "starvation_first"
        else:
            assert p.hunger < 3 and p.age == reason[0]
            mechanism = "synthetic_age_draw" if reason[1] < 64 else "synthetic_terminal_cap"
        changes.append(dict(tick=o.effective_tick, group=o.group, former=o.previous,
                            successor=o.current, trigger=mechanism, death_age=p.age,
                            direct_child=(None if o.current is None else
                                          o.previous in w.people[o.current].parents)))
    summary = {str(t): sum(e["tick"] <= t for e in changes) for t in CUTOFFS}
    return dict(changes=changes, cumulative=summary, final_living=len(w.living()),
                age_rule_population_deaths=len(w.synthetic_deaths))


def run(seed, world_types=(("rotation", Rotation), ("child_priority", Child)), outcome=_outcome):
    arms = {}
    setup = []
    for name, cls in world_types:
        w, initial = make_world(seed=seed, probability=.5, horizon=STEPS, world_class=cls)
        w.mortality_seed = seed
        w.synthetic_deaths = {}
        arms[name] = w
        setup.append(initial)
    a, b = arms.values()
    assert setup[0] == setup[1] and a.report() == b.report() and _rng_states(a) == _rng_states(b)
    divergence = None
    for _ in range(STEPS):
        a.step()
        b.step()
        if divergence is not None:
            continue
        if a.executives != b.executives:
            divergence = a.tick
        else:
            assert a.report() == b.report() and _rng_states(a) == _rng_states(b)
            assert a.synthetic_deaths == b.synthetic_deaths
    return dict(seed=seed, first_selector_divergence=divergence,
                arms={k: outcome(w) for k, w in arms.items()})


def evaluate():
    rows = [run(s) for s in SEEDS]
    totals = {str(t): {arm: sum(r["arms"][arm]["cumulative"][str(t)] for r in rows)
                       for arm in ("rotation", "child_priority")} for t in CUTOFFS}
    return dict(scope="synthetic sensitivity only; no calendar mapping", age_after_tick_bands=BANDS,
                threshold_denominator=64, cutoffs=CUTOFFS, fertility_setting="1/2",
                exit_enabled=False, results=rows, pooled_ends=totals)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
