"""Repeat the unchanged 2 x 2 mortality/selector contrast on fresh seeds."""

from concurrent.futures import ProcessPoolExecutor
import json

from validation.succession_near_cap.assay import (
    ARMS, CUTOFFS, NAMES, SCREEN_FRACTION, NearChild, NearRotation, baseline,
    near_outcome, run,
)

SEEDS = tuple(range(100, 116))
PRIMARY_CUTOFF = str(CUTOFFS[-1])
RULES = ("fixed_cap", "near_cap")
FIELDS = ("final_living", "living_person_snapshots", "living_office_snapshots")


def trial(seed):
    assert seed in SEEDS
    near = run(seed, tuple(zip(NAMES, (NearRotation, NearChild), strict=True)), near_outcome)
    fixed = {name: baseline(seed, cls) for name, cls in ARMS if name in NAMES}
    modes = {}
    for rule, arms in zip(RULES, (fixed, near["arms"]), strict=True):
        modes[rule] = {name: {**{f: v[f] for f in FIELDS},
                             "ends": v["cumulative"][PRIMARY_CUTOFF]} for name, v in arms.items()}
    return dict(seed=seed, rules=modes, first_near_cap_selector_divergence=near["first_selector_divergence"])


def summarize(rows):
    if tuple(row["seed"] for row in rows) != SEEDS:
        raise ValueError("holdout must contain every locked seed in order")
    pairs = []
    for row in rows:
        gaps = {rule: row["rules"][rule]["rotation"]["ends"] -
                row["rules"][rule]["child_priority"]["ends"] for rule in RULES}
        pairs.append(dict(gaps, seed=row["seed"],
                          attenuation=gaps["fixed_cap"] - gaps["near_cap"]))
    distributions = {}
    for key in (*RULES, "attenuation"):
        values = [p[key] for p in pairs]
        pooled = sum(values)
        distributions[key] = dict(positive=sum(d > 0 for d in values),
                                  negative=sum(d < 0 for d in values),
                                  ties=values.count(0), pooled=pooled,
                                  leave_one_out=[pooled - max(values), pooled - min(values)])
    totals = {rule: {arm: {f: sum(row["rules"][rule][arm][f] for row in rows)
                           for f in (*FIELDS, "ends")} for arm in NAMES} for rule in RULES}
    floor, denominator = SCREEN_FRACTION
    screen = {}
    for arm in NAMES:
        n, f = (totals[rule][arm] for rule in ("near_cap", "fixed_cap"))
        screen[arm] = dict(
            extinct_seeds=[row["seed"] for row in rows
                           if not row["rules"]["near_cap"][arm]["final_living"]],
            final_headcount=denominator * n["final_living"] >= floor * f["final_living"],
            living_exposure=denominator * n["living_person_snapshots"] >= floor * f["living_person_snapshots"])
    return dict(primary_cutoff=int(PRIMARY_CUTOFF), scope="synthetic holdout; no historical evidence",
                rows=rows, pairs=pairs, distributions=distributions, totals=totals, screen=screen)


def evaluate(workers=4):
    with ProcessPoolExecutor(max_workers=workers) as pool:
        return summarize(list(pool.map(trial, SEEDS)))


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
