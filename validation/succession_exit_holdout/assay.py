"""Locked open-exit holdout and prior closed-control replication."""

from concurrent.futures import ProcessPoolExecutor
import json

from validation.succession_exit_mortality.assay import ARMS, trial

SEEDS = tuple(range(100, 116))
FIELDS = ("office_ends", "death", "departure", "household_moves", "person_moves",
          "final_living", "living_person_snapshots", "living_office_snapshots",
          "death_with_prior_phase_exit")
LAWS = ("fixed", "near")


def compact(r):
    return {"seed": r["seed"], "matrix": {
        k: {a: {f: d[a][f] for f in FIELDS} for a in ARMS}
        for k, d in r["matrix"].items()}}


def run_seed(seed):
    return compact(trial(seed))


def signs(values):
    return dict(total=sum(values), greater=sum(n > 0 for n in values),
                less=sum(n < 0 for n in values), ties=values.count(0))


def summarize(rows):
    if tuple(r["seed"] for r in rows) != SEEDS:
        raise ValueError("all locked seeds must appear in their original order")
    totals = {}
    pairs = []
    for law in LAWS:
        totals[law] = {}
        gaps = {}
        for mode in ("closed", "open"):
            key = f"{law}_{mode}"
            cells = [r["matrix"][key] for r in rows]
            totals[law][mode] = {a: {f: sum(c[a][f] for c in cells) for f in FIELDS} for a in ARMS}
            gaps[mode] = [c["rotation"]["office_ends"] - c["priority"]["office_ends"]
                          for c in cells]
            totals[law][mode]["gap"] = signs(gaps[mode])
        changes = [o-c for o, c in zip(gaps["open"], gaps["closed"], strict=True)]
        totals[law]["change"] = signs(changes)
        pairs.extend(dict(seed=s, law=law, closed=c, open=o, open_minus_closed=d)
                     for s, c, o, d in zip(SEEDS, gaps["closed"], gaps["open"], changes, strict=True))
    return dict(rows=rows, totals=totals, pairs=pairs, steps=48,
                interpretation="simulation holdout for open cells only")


def evaluate():
    with ProcessPoolExecutor(max_workers=4) as pool:
        return summarize(list(pool.map(run_seed, SEEDS)))


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
