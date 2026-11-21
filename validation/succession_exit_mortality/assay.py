"""Cross the frozen succession comparison with ordinary three-site mobility."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json

from empirical.succession.vacancy_policy import ChildPriorityWorld
from institutional_lab.paired_exit_assay import _rng_states
from validation.succession_near_cap.assay import NearChild, NearRotation, Snapshots
from validation.succession_synthetic_hazard.assay import SEEDS, STEPS
from validation.v17_mechanisms.common_fixture import make_world


class FixedChild(Snapshots, ChildPriorityWorld):
    pass


class FixedRotation(FixedChild):
    def _child_priority_enabled(self):
        return False


LAWS = {"fixed": (FixedRotation, FixedChild), "near": (NearRotation, NearChild)}
ARMS = ("rotation", "priority")


def outcomes(w):
    moves = [e for e in w.mechanism_events if e["event"] == "migration_committed"]
    joined = {(e["tick"], e["origin"], pid): e["destination"]
              for e in moves for pid in e["household"]}
    counts = Counter()
    departures = []
    selections = {(e.opening, e.group): e for e in w.vacancy_selections()}
    for opening in w.executive_openings():
        reason = opening.exit_evidence()
        if reason is None:
            continue
        counts["office_ends"] += 1
        key = (opening.effective_tick - 1, opening.group, opening.previous)
        if reason.name == "DEATH":
            counts["death"] += 1
            counts["death_with_prior_phase_exit"] += key in joined
            sel = selections[opening.effective_tick, opening.group]
            counts["death_with_eligible_child"] += bool(sel.eligible_children)
            counts["death_child_selected"] += sel.chosen in sel.eligible_children
        elif reason.name == "DEPARTURE":
            assert joined[key] == opening.previous_group
            counts["departure"] += 1
            departures.append(dict(opening=opening.effective_tick, incumbent=opening.previous,
                                   origin=opening.group, destination=joined[key]))
        else:
            raise AssertionError(f"Unexpected end: {reason}")
    count_keys = ("office_ends", "death", "death_with_prior_phase_exit", "death_with_eligible_child",
                  "death_child_selected", "departure")
    return {**w.exposure(), **{key: counts[key] for key in count_keys},
            "household_moves": len(moves), "person_moves": len(joined),
            "movement_food": sum(e["food_cost"] for e in moves),
            "prior_phase_departures": departures}


def trial(seed):
    matrix = {}
    for law, classes in LAWS.items():
        for enabled in (False, True):
            key = f"{law}_{'open' if enabled else 'closed'}"
            worlds = [make_world(seed, probability=.5, horizon=STEPS,
                                 exit_enabled=enabled, world_class=cls) for cls in classes]
            (a, initial), (b, other) = worlds
            assert initial == other and a.report() == b.report()
            assert _rng_states(a) == _rng_states(b)
            for w, _ in worlds:
                w.mortality_seed = seed
                w.synthetic_deaths = {}
            first = None
            for _ in range(STEPS):
                a.step()
                b.step()
                if first is None:
                    if a.executives != b.executives:
                        first = a.tick
                    else:
                        assert a.report() == b.report() and _rng_states(a) == _rng_states(b)
            matrix[key] = {**{arm: outcomes(w) for arm, (w, _) in zip(ARMS, worlds, strict=True)},
                           "first_selector_divergence": first}
    return dict(seed=seed, matrix=matrix)


def summarize(rows):
    assert tuple(r["seed"] for r in rows) == SEEDS
    pooled = {}
    for key, cell in rows[0]["matrix"].items():
        pooled[key] = {arm: {field: sum(r["matrix"][key][arm][field] for r in rows)
                             for field, n in cell[arm].items() if type(n) is int}
                       for arm in ARMS}
        gaps = [r["matrix"][key]["rotation"]["office_ends"]
                - r["matrix"][key]["priority"]["office_ends"] for r in rows]
        pooled[key]["gap"] = dict(total=sum(gaps), positive=sum(v > 0 for v in gaps),
                                  negative=sum(v < 0 for v in gaps), ties=gaps.count(0))
    return dict(rows=rows, pooled=pooled, steps=STEPS, scope="synthetic ordinary-mobility comparison")


def evaluate():
    with ProcessPoolExecutor(max_workers=4) as pool:
        return summarize(list(pool.map(trial, SEEDS)))


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
