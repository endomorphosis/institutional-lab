"""Paired trajectories with ordinary engine demography and different selectors."""

from dataclasses import asdict
import json

from empirical.succession.handover import ObservedHandoverWorld
from institutional_lab.paired_exit_assay import _digest, _rng_states
from validation.v17_mechanisms.common_fixture import make_world

SEEDS = tuple(range(8))
STEPS = 24


class Trace(ObservedHandoverWorld):
    def _apply_executive_transitions(self, upcoming_tick):
        if upcoming_tick == 0:
            self.ages = []
        super()._apply_executive_transitions(upcoming_tick)
        for h in reversed(self._handovers):
            if h.opening != upcoming_tick:
                break
            self.ages.append((h.opening, h.group, None if h.successor is None else self.people[h.successor].age))


class Rotation(Trace):
    def _child_priority_enabled(self):
        return False


def run(seed):
    arms = {}
    worlds = {name: make_world(seed=seed, probability=.5, horizon=STEPS, world_class=cls)
              for name, cls in (("rotation", Rotation), ("child_priority", Trace))}
    a, b = (w for w, _ in worlds.values())
    assert a.report() == b.report() and _rng_states(a) == _rng_states(b)
    assert worlds["rotation"][1] == worlds["child_priority"][1]
    initial = _digest(dict(report=a.report(), rng=_rng_states(a)))
    first_divergence = None
    for _ in range(STEPS):
        a.step()
        b.step()
        if first_divergence is None and a.executives != b.executives:
            first_divergence = a.tick
        if first_divergence is None:
            assert a.report() == b.report() and _rng_states(a) == _rng_states(b)
    for name, (w, _) in worlds.items():
        ages = {(t, g): age for t, g, age in w.ages}
        events = [dict(asdict(h), successor_opening_age=ages[h.opening, h.group]) for h in w.handovers()]
        arms[name] = dict(events=events, final_living=len(w.living()),
                          last_executives=w.executives, final_rng_sha256=_digest(_rng_states(w)))
    return dict(seed=seed, initial_sha256=initial, first_selector_divergence=first_divergence, arms=arms)


def evaluate(seeds=SEEDS):
    runs = [run(seed) for seed in seeds]
    return dict(seeds=list(seeds), steps=STEPS, fertility_setting="1/2",
                exit_enabled=False, trajectories=runs,
                summary={arm: dict(
                    ends=sum(len(r["arms"][arm]["events"]) for r in runs),
                    direct_child=sum(h["direct_child"] is True for r in runs
                                     for h in r["arms"][arm]["events"]),
                    child_option=sum(bool(h["eligible_children"]) for r in runs
                                     for h in r["arms"][arm]["events"]),
                    empty_successor=sum(h["successor"] is None for r in runs
                                        for h in r["arms"][arm]["events"]))
                         for arm in ("rotation", "child_priority")})


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
