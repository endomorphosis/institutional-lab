"""Replay the seed panel with a validation-only same-age nonchild replacement."""

from dataclasses import replace
import json

from institutional_lab.paired_exit_assay import _rng_states
from validation.succession_seed_panel.assay import SEEDS, STEPS, Trace
from validation.v17_mechanisms.common_fixture import make_world


class RiskSetTrace(Trace):
    substitute = False
    prefer_child = True

    def _child_priority_enabled(self):
        return self.prefer_child

    def _select_executive_replacement(self, group, previous, candidates, upcoming_tick):
        if upcoming_tick == 0 and not hasattr(self, "risk_sets"):
            self.risk_sets = {}
        selected = super()._select_executive_replacement(group, previous, candidates, upcoming_tick)
        if previous is None or self.people[previous].alive:
            return selected
        ages = {pid: self.people[pid].age for pid in candidates}
        children = [pid for pid in candidates if previous in self.people[pid].parents]
        oldest = min(children, key=lambda pid: (-ages[pid], pid), default=None)
        matched = [pid for pid in candidates if pid not in children and ages[pid] == ages.get(oldest)]
        outcome = min(matched) if self.substitute and matched else selected
        if self.substitute and outcome != selected:
            # Keep inherited selection receipts consistent with the executed choice.
            self._vacancy_selection[-1] = replace(self._vacancy_selection[-1], chosen=outcome)
        self.risk_sets[upcoming_tick, group] = dict(
            former=previous, roster={str(pid): ages[pid] for pid in candidates}, children=children,
            oldest_child=oldest, same_age_nonchildren=matched, chosen=outcome)
        return outcome


class Rotation(RiskSetTrace):
    prefer_child = False


class SameAgeNonchild(Rotation):
    substitute = True


ARMS = (("rotation", Rotation), ("child_priority", RiskSetTrace), ("same_age_nonchild", SameAgeNonchild))


def _arm(world):
    appointments = []
    opening_ages = {(t, g): age for t, g, age in world.ages}
    for h in world.handovers():
        risk = world.risk_sets[h.opening, h.group]
        assert h.end == "DEATH" and h.meal_death.conditions == ("maximum_age",)
        assert h.successor == risk["chosen"]
        appointments.append(dict(
            opening=h.opening, group=h.group, former=h.former, successor=h.successor,
            age=opening_ages[h.opening, h.group], direct_child=h.direct_child,
            child_option=risk["oldest_child"] is not None,
            exact_match=bool(risk["same_age_nonchildren"])))
    return dict(ends=appointments, final_living=len(world.living()))


def run(seed):
    worlds = {}
    initial = []
    for name, cls in ARMS:
        world, setup = make_world(seed=seed, probability=.5, horizon=STEPS, world_class=cls)
        worlds[name] = world
        initial.append(setup)
    a, b, c = worlds.values()
    assert initial[0] == initial[1] == initial[2]
    assert a.report() == b.report() == c.report() and _rng_states(a) == _rng_states(b) == _rng_states(c)
    first = None
    for _ in range(STEPS):
        a.step()
        b.step()
        c.step()
        if first is not None:
            continue
        if a.executives == b.executives == c.executives:
            assert a.report() == b.report() == c.report() and _rng_states(a) == _rng_states(b) == _rng_states(c)
            continue
        openings = []
        for (tick, group), row in a.risk_sets.items():
            if tick != a.tick:
                continue
            other = [w.risk_sets[tick, group] for w in (b, c)]
            assert all({k: v for k, v in x.items() if k != "chosen"} ==
                       {k: v for k, v in row.items() if k != "chosen"} for x in other)
            openings.append(dict(group=group, **{k: v for k, v in row.items() if k != "chosen"},
                                 choices=dict(zip(worlds, [row["chosen"], *(x["chosen"] for x in other)]))))
        first = dict(tick=a.tick, openings=openings)
    return dict(seed=seed, first_divergence=first, arms={name: _arm(w) for name, w in worlds.items()})


def evaluate(seeds=SEEDS):
    runs = [run(seed) for seed in seeds]
    rows = [o for r in runs if r["first_divergence"] is not None for o in r["first_divergence"]["openings"]
            if o["choices"]["child_priority"] != o["choices"]["rotation"]]
    summary = {}
    for name, _ in ARMS:
        events = [h for r in runs for h in r["arms"][name]["ends"]]
        summary[name] = dict(
            ends=len(events), opening_age_sum=sum(h["age"] for h in events if h["age"] is not None),
            appointed=sum(h["successor"] is not None for h in events),
            direct_child=sum(h["direct_child"] is True for h in events),
            child_option=sum(h["child_option"] for h in events),
            exact_match=sum(h["exact_match"] for h in events))
    return dict(steps=STEPS, maximum_age=24, fertility_setting="1/2", exit_enabled=False,
                first_divergence_support=dict(changed_child_choices=len(rows),
                                              exact_matches=sum(bool(r["same_age_nonchildren"]) for r in rows)),
                trajectories=runs, summary=summary)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
