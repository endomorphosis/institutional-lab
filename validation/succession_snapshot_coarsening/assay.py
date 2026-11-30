"""Replay succession worlds and audit lower-resolution office snapshots."""
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path

from validation.succession_exit_mortality import assay as experiment
from validation.succession_exit_holdout import assay as holdout

CADENCES = (1, 2, 4, 8)
ARCHIVE = Path(holdout.__file__).with_name("report.json")
ARCHIVE_SHA = "6207c99bddfd8a1ed003dc722a44186bb14cb0909d9e247d1016759b96ab87b8"


def schedules(steps):
    return {
        f"{cadence}:{phase}": sorted({0, steps, *range(phase, steps+1, cadence)})
        for cadence in CADENCES for phase in range(cadence)
    }


def sparse_counts(identities, endpoints):
    """Office identity sampled at endpoints; vacancies can hide intervening spells."""
    if (len(identities) < 2 or not endpoints or endpoints[0] != 0
            or endpoints[-1] != len(identities)-1 or sorted(set(endpoints)) != endpoints):
        raise ValueError("ordered schedule must cover trace bounds")
    count = Counter(dict(truth=0, apparent=0, missed=0, same_identity_return_intervals=0,
                         empty_left_hidden_end_intervals=0))
    for start, stop in zip(endpoints, endpoints[1:]):
        for group in range(3):
            prior, after = identities[start][group], identities[stop][group]
            truth = sum(identities[i-1][group] is not None and
                        identities[i-1][group] != identities[i][group]
                        for i in range(start+1, stop+1))
            apparent = int(prior is not None and prior != after)
            if truth < apparent:
                raise ArithmeticError("snapshot count exceeds phase-complete truth")
            count["truth"] += truth
            count["apparent"] += apparent
            count["missed"] += truth-apparent
            count["same_identity_return_intervals"] += bool(truth and prior is not None and prior == after)
            count["empty_left_hidden_end_intervals"] += bool(truth and prior is None)
    return dict(count)


def run_seed(seed):
    results = {}
    for law, classes in experiment.LAWS.items():
        arms = {}
        initial = None
        for name, cls in zip(experiment.ARMS, classes, strict=True):
            world, setup = experiment.make_world(seed, probability=.5, horizon=experiment.STEPS,
                                                  exit_enabled=True, world_class=cls)
            if initial is not None and initial != setup:
                raise ValueError("paired initial setup differs")
            initial = setup
            world.mortality_seed, world.synthetic_deaths = seed, {}
            for _ in range(experiment.STEPS):
                world.step()
            openings = world.executive_openings()
            if [(o.effective_tick, o.group) for o in openings] != [
                    (i, g) for i in range(experiment.STEPS+1) for g in range(3)]:
                raise ValueError("incomplete opening grid")
            ids = [tuple(o.current for o in openings[i:i+3]) for i in range(0, len(openings), 3)]
            actual = experiment.outcomes(world)
            arms[name] = dict(
                reference={k: actual[k] for k in holdout.FIELDS},
                snapshot={key: sparse_counts(ids, ticks) for key, ticks in schedules(experiment.STEPS).items()},
            )
        results[law] = arms
    return dict(seed=seed, laws=results)


def classify(full, sparse):
    if full*sparse < 0:
        return "strict_reversal"
    if full and not sparse:
        return "lost_to_tie"
    if sparse and not full:
        return "created_from_tie"
    return "sign_retained"


def report(rows, archived):
    if tuple(row["seed"] for row in rows) != holdout.SEEDS:
        raise ValueError("unexpected seed panel")
    if tuple(row["seed"] for row in archived["rows"]) != holdout.SEEDS:
        raise ValueError("unexpected reference panel")
    schedule = schedules(experiment.STEPS)
    totals = {}
    for law in experiment.LAWS:
        for row, ref in zip(rows, archived["rows"], strict=True):
            for name, data in row["laws"][law].items():
                if data["reference"] != ref["matrix"][law+"_open"][name]:
                    raise ValueError("phase-complete simulation failed archive parity")
                for count in data["snapshot"].values():
                    if count["truth"] != data["reference"]["office_ends"]:
                        raise ValueError("snapshot intervals failed to partition the complete count")
        choices = {}
        for key in schedule:
            compare = Counter()
            per_seed = []
            for row in rows:
                a, b = (row["laws"][law][k]["snapshot"][key] for k in experiment.ARMS)
                full = a["truth"]-b["truth"]
                sparse = a["apparent"]-b["apparent"]
                if full-sparse != a["missed"]-b["missed"]:
                    raise ArithmeticError("paired miss accounting mismatch")
                compare[classify(full, sparse)] += 1
                per_seed.append(dict(seed=row["seed"], full=full, sparse=sparse))
            sums = {a: {k: sum(r["laws"][law][a]["snapshot"][key][k] for r in rows)
                        for k in rows[0]["laws"][law][a]["snapshot"][key]} for a in experiment.ARMS}
            choices[key] = dict(arms=sums, sign_classification=dict(compare),
                                complete_gap=sum(x["full"] for x in per_seed),
                                apparent_gap=sum(x["sparse"] for x in per_seed), per_seed=per_seed)
        totals[law] = choices
    return dict(
        schema="institutional-lab/succession-snapshot-coarsening/v1",
        scope="Synthetic observer sensitivity; no change to policy, outcome process, or calibration.",
        source="validation/succession_exit_holdout/report.json",
        steps=experiment.STEPS, seeds=holdout.SEEDS, schedules=schedule, totals=totals,
    )


def evaluate():
    raw = ARCHIVE.read_bytes()
    if sha256(raw).hexdigest() != ARCHIVE_SHA:
        raise ValueError("locked succession holdout archive changed")
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(run_seed, holdout.SEEDS))
    return {**report(rows, json.loads(raw)), "source_sha256": sha256(raw).hexdigest()}


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
