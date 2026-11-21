"""At the first changed vacancy, substitute one same-age eligible non-child."""

from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

from institutional_lab.paired_exit_assay import _digest, _rng_states
from validation.succession_near_cap.assay import NearChild, NearRotation
from validation.v17_mechanisms.common_fixture import make_world

FOLLOW_UP = 8


class BranchWorld(NearChild):
    target = None

    def _select_executive_replacement(self, group, previous, candidates, upcoming_tick):
        chosen = super()._select_executive_replacement(group, previous, candidates, upcoming_tick)
        if self.target is not None and self.target[:2] == (upcoming_tick, group):
            original, alternative = self.target[2:]
            assert chosen == original and alternative in candidates
            assert previous not in self.people[alternative].parents
            assert self.people[alternative].age == self.people[original].age
            self.target = None
            return alternative
        return chosen


def endpoint(w, group, tick, pid):
    stop = tick + FOLLOW_UP
    first = next((o for o in w.executive_openings()
                  if tick < o.effective_tick <= stop and o.group == group and o.previous == pid
                  and o.exit_evidence() is not None), None)
    return dict(pid=pid, end=first.exit_evidence().name if first else "RIGHT_CENSORED",
                elapsed=first.effective_tick - tick if first else FOLLOW_UP)


def run(item):
    seed = item["seed"]
    first = item["first_divergence"]
    assert first is not None and len(first["changed"]) == 1
    tick = first["tick"]
    old = first["changed"][0]
    g = old["group"]
    r, initial = make_world(seed, .5, exit_enabled=True, horizon=48, world_class=NearRotation)
    c, other = make_world(seed, .5, exit_enabled=True, horizon=48, world_class=BranchWorld)
    assert initial == other
    for w in (r, c):
        w.mortality_seed, w.synthetic_deaths = seed, {}
    for _ in range(tick - 1):
        assert r.report() == c.report() and _rng_states(r) == _rng_states(c)
        r.step()
        c.step()
    assert r.report() == c.report() and _rng_states(r) == _rng_states(c)
    pre = _digest(dict(report=c.report(), rng=_rng_states(c)))
    ages = {pid: person.age for pid, person in c.people.items()}
    c.step()
    r.step()
    sx, sy = [next(o for o in w.vacancy_selections() if o.opening == tick and o.group == g)
              for w in (r,c)]
    assert sx.eligible == sy.eligible and sx.eligible_children == sy.eligible_children
    assert sx.incumbent == sy.incumbent == old["former"]
    child, age = old["priority"]
    assert sx.chosen == old["rotation"][0] and sy.chosen == child and sy.used_child_priority
    roster = [[p, ages[p], p in sy.eligible_children] for p in sy.eligible]
    assert sx.chosen is not None
    assert [sx.chosen, ages[sx.chosen]] == old["rotation"]
    assert next(x for x in roster if x[0] == child) == [child, age, True]
    alternatives = [p for p, a, kin in roster if a == age and not kin]
    branch = None
    if alternatives:
        alternative = min(alternatives)
        copy, setup = make_world(seed, .5, exit_enabled=True, horizon=48, world_class=BranchWorld)
        assert initial == setup
        copy.mortality_seed, copy.synthetic_deaths = seed, {}
        for _ in range(tick - 1):
            copy.step()
        assert pre == _digest(dict(report=copy.report(), rng=_rng_states(copy)))
        copy.target = (tick, g, child, alternative)
        copy.step()
        assert copy.target is None and copy.executives[g] == alternative
        assert c.executives[g] == child
        assert all(a == b for i, (a,b) in enumerate(zip(c.executives, copy.executives, strict=True))
                   if i != g)
        for _ in range(FOLLOW_UP):
            c.step()
            copy.step()
        branch = dict(priority=endpoint(c, g, tick, child),
                      same_age_non_child=endpoint(copy, g, tick, alternative))
    return dict(seed=seed, opening=tick, group=g, former=sy.incumbent,
                rotation=old["rotation"], priority=old["priority"], roster=roster,
                alternatives=alternatives, branch=branch)


def summarize(rows):
    assert [r["seed"] for r in rows] == list(range(100,116))
    supported = [r["seed"] for r in rows if r["alternatives"]]
    return dict(rows=rows, supported=supported, unsupported=16-len(supported),
                follow_up_openings=FOLLOW_UP, scope="first changed opening; exact-age non-child only")


def evaluate():
    prior = Path(__file__).parent.parent / "succession_tenure_exposure/report.json"
    rows = json.loads(prior.read_text())["rows"]
    with ProcessPoolExecutor(max_workers=4) as pool:
        return summarize(list(pool.map(run, rows)))


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
