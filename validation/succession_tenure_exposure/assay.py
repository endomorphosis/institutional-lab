"""Locate the simulated age-risk contrast in age at entry versus time in office."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
import json

from institutional_lab.paired_exit_assay import _rng_states
from validation.succession_near_cap.assay import NearChild, NearRotation, hazard
from validation.succession_office_exposure.assay import render
from validation.succession_exit_holdout.assay import SEEDS
from validation.v17_mechanisms.common_fixture import make_world

ARMS = ("rotation", "priority")


class Trace:
    def _apply_executive_transitions(self, upcoming_tick):
        super()._apply_executive_transitions(upcoming_tick)
        if upcoming_tick == 0:
            self.entry = {}
            self.entries_at = {}
            self.exposure_table = Counter()
        for row in reversed(self._executive_openings):
            if row.effective_tick != upcoming_tick:
                break
            if row.previous == row.current:
                continue
            if row.current is None:
                self.entry.pop(row.group, None)
                continue
            age = self.people[row.current].age
            # Initialization precedes the first meal; count age increment at
            # that meal as 1, as for any later appointment's opening meal.
            first_meal = max(1, upcoming_tick)
            self.entry[row.group] = (row.current, age, first_meal)
            self.entries_at[upcoming_tick, row.group] = (row.current, age)

    def _age_mortality(self, person):
        # Hunger already screened by the kernel, still before migration/birth.
        if self.tick < 48 and person.pid in self.executives:
            pid, age, first_meal = self.entry[person.group]
            duration = self.tick - first_meal + 1
            assert pid == person.pid and duration >= 1 and person.age == age + duration
            self.exposure_table[duration, age] += 1
        return super()._age_mortality(person)


class Rotation(Trace, NearRotation):
    pass


class Priority(Trace, NearChild):
    pass


def trial(seed):
    worlds = [make_world(seed, .5, horizon=48, exit_enabled=True, world_class=cls)
              for cls in (Rotation, Priority)]
    (r, initial), (c, other) = worlds
    assert initial == other and r.report() == c.report() and _rng_states(r) == _rng_states(c)
    for w in (r, c):
        w.mortality_seed, w.synthetic_deaths = seed, {}
    first = None
    for tick in range(1, 49):
        r.step()
        c.step()
        if first is not None:
            continue
        if r.executives == c.executives:
            assert r.report() == c.report() and _rng_states(r) == _rng_states(c)
            continue
        changes = []
        for g, (a, b) in enumerate(zip(r.executives, c.executives, strict=True)):
            if a == b:
                continue
            sx, sy = [next(x for x in w.vacancy_selections() if x.opening == tick and x.group == g)
                      for w in (r,c)]
            assert sx.eligible == sy.eligible and sx.eligible_children == sy.eligible_children
            assert sx.incumbent == sy.incumbent and sy.used_child_priority and a is not None and b is not None
            assert not r.people[sx.incumbent].alive and sx.chosen == a and sy.chosen == b
            changes.append(dict(group=g, former=sx.incumbent, eligible=len(sx.eligible),
                                eligible_children=len(sx.eligible_children),
                                rotation=list(r.entries_at[tick,g]), priority=list(c.entries_at[tick,g])))
        first = dict(tick=tick, changed=changes)
    return dict(seed=seed, first_divergence=first,
                tables={arm: [[d,a,n] for (d,a),n in sorted(w.exposure_table.items())]
                        for arm,w in zip(ARMS,(r,c),strict=True)})


def by_duration(table):
    slots, weight = Counter(), Counter()
    for d,a,n in table:
        slots[d] += n
        weight[d] += n * hazard(a+d)
    return slots, weight


def decompose(arms):
    ns, ws = zip(*(by_duration(arms[a]) for a in ARMS), strict=True)
    duration = composition = Fraction(0)
    shared = unmatched = 0
    for d in sorted(ns[0].keys() | ns[1].keys()):
        n0,n1 = (n[d] for n in ns)
        h0,h1 = (Fraction(w[d], n[d]) if n[d] else None for n,w in zip(ns,ws,strict=True))
        if n0 and n1:
            shared += 1
        else:
            unmatched += 1
            # Unobserved rate equals observed rate, assigning unmatched
            # exposure to duration, not an invented between-arm age contrast.
            h0,h1 = (h1 if h0 is None else h0, h0 if h1 is None else h1)
        duration += (n1-n0) * (h0+h1) / 2
        composition += (n0+n1) * (h1-h0) / 2
    weights = [sum(w.values()) for w in ws]
    assert duration + composition == weights[1] - weights[0]
    return dict(weights=weights, duration_weight=str(duration), age_at_entry_weight=str(composition),
                shared_durations=shared, unmatched_durations=unmatched)


def summarize(rows):
    assert tuple(r["seed"] for r in rows) == SEEDS
    arms = {a: [v for r in rows for v in r["tables"][a]] for a in ARMS}
    first_pairs = [x["priority"][1] - x["rotation"][1]
                   for r in rows if r["first_divergence"] for x in r["first_divergence"]["changed"]]
    return dict(rows=rows, denominator=64, meal_ticks=[1,47],
                age_gap_at_first_divergence=dict(younger=sum(x<0 for x in first_pairs),
                                                older=sum(x>0 for x in first_pairs),
                                                same=first_pairs.count(0)),
                accounting=decompose(arms), scope="descriptive near-cap open holdout only")


def evaluate():
    with ProcessPoolExecutor(max_workers=4) as pool:
        return summarize(list(pool.map(trial, SEEDS)))


if __name__ == "__main__":
    print(render(evaluate()))
