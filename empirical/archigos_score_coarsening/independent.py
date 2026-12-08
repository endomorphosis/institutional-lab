"""Cross-check frozen Archigos scoring from records and independent coarsenings."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from empirical.archigos_spell_clocks.assay import read_records, anniversary

SOURCE = "3e3b4092a7ac5a7e78cd86df6e6287c69027bf6fe60c9396adf136a39b1943ad"
PRIOR = "049e1483c85ee13ebaa68b481071e6d7699082cd03b9a9440d0afb8609531744"
WINDOWS = {"training": (1950, 1974), "held_out": (1980, 2009), "right_edge": (2010, 2015)}
EVENTS = ("regular_exit", "irregular_exit", "foreign_exit", "other_exit")
CONT = "continuing"
LEGAL = tuple((k, k) for k in EVENTS) + tuple((CONT, k) for k in (*EVENTS, CONT))
TARGETS = {
    "path": lambda k: k,
    "timing": lambda k: 0 if k[0] != CONT else 1 if k[1] != CONT else 2,
    "cause_at_five": lambda k: k[1],
    "any_exit_at_five": lambda k: k[1] != CONT,
}


def require(ok):
    if not ok:
        raise ValueError("independent score check mismatch")


def support(start, end, kind):
    codes = {"Regular": EVENTS[:1], "Irregular": EVENTS[1:2], "Foreign": EVENTS[2:3],
             "Natural Death": EVENTS[3:], "Retired Due to Ill Health": EVENTS[3:],
             "Suicide": EVENTS[3:], "Unknown": EVENTS, "Still in Office": (*EVENTS, CONT)}
    one, five = (anniversary(start, j) for j in (1, 5))
    choices = []
    for horizon in (one, five):
        definite_continue = horizon < end or (kind == "Still in Office" and horizon == end)
        choices.append((CONT,) if definite_continue else codes[kind])
    paths = [k for k in product(*choices) if k[0] in (CONT, k[1])]
    require(bool(paths))
    return paths


def fit(rows):
    require(rows and all(len(paths) == 1 for paths in rows))
    counts = Counter(paths[0] for paths in rows)
    first, last = (Counter(k[i] for k in (paths[0] for paths in rows)) for i in (0, 1))
    weights = {k: first[k[0]]*last[k[1]] for k in LEGAL}
    return ({k: Q(counts[k], len(rows)) for k in LEGAL},
            {k: Q(v, sum(weights.values())) for k, v in weights.items()})


def score_tables(a, b):
    result = {}
    for name, label in TARGETS.items():
        pa, pb = Counter(), Counter()
        for cell in LEGAL:
            pa[label(cell)] += a[cell]
            pb[label(cell)] += b[cell]
        # Score difference of norms − twice the difference at the observed label.
        constant = sum(v*v for v in pb.values()) - sum(v*v for v in pa.values())
        result[name] = {k: constant + 2*(pa[label(k)]-pb[label(k)]) for k in LEGAL}
    return result


def build(path):
    raw = (HERE.parent / "archigos_joint_trajectories" / "report.json").read_bytes()
    require(sha256(raw).hexdigest() == PRIOR)
    prior = json.loads(raw)
    require(sha256(path.read_bytes()).hexdigest() == prior["source_sha256"] == SOURCE)
    cohorts = {w: [] for w in WINDOWS}
    source_rows = read_records(path)
    require(len(source_rows) == prior["archive_spells"] == len({row[0] for row in source_rows}))
    for _, _, start, end, entry, kind in source_rows:
        if entry in ("Regular", "Irregular"):
            for name, (lo, hi) in WINDOWS.items():
                if lo <= start.year <= hi:
                    cohorts[name].append((entry, support(start, end, kind)))
                    break
    scores = {}
    for entry in ("Regular", "Irregular"):
        a, b = fit([p for g, p in cohorts["training"] if g == entry])
        for model, law in (("coherent", a), ("independent_conditioned", b)):
            orig = prior["laws"][entry][model]["mass"]
            require({k: Q(v) for k,v in orig.items() if Q(v)} ==
                    {"→".join(k): v for k,v in law.items() if v})
        scores[entry] = score_tables(a, b)
    reports = {}
    for name, rows in cohorts.items():
        n = len(rows)
        parts = {}
        sums = {}
        for target, label in TARGETS.items():
            outcomes = [[scores[g][target][k] for k in paths] for g, paths in rows]
            endpoints = [sum(f(v) for v in outcomes)/n for f in (min, max)]
            sums[target] = endpoints
            parts[target] = dict(cells=len({label(k) for k in LEGAL}),
                                 unresolved=sum(len({label(k) for k in p}) > 1 for _, p in rows),
                                 paired_gap=list(map(str, endpoints)))
        old = prior["windows"][name]["trajectory_brier_baseline_minus_coherent"]["independent_conditioned"]
        require(old == dict(n=n, unresolved=parts["path"]["unresolved"],
                            paired_gap=parts["path"]["paired_gap"]))
        candidates = [[sum(scores[g][t][p] for t in TARGETS)/4 for p in paths] for g, paths in rows]
        shared = [sum(f(v) for v in candidates)/n for f in (min, max)]
        relaxed = [sum(v[i] for v in sums.values())/4 for i in (0, 1)]
        require(relaxed[0] <= shared[0] <= shared[1] <= relaxed[1])
        reports[name] = dict(n=n, targets=parts, blend=dict(
            paired_gap=list(map(str, shared)), separate_relaxation=list(map(str, relaxed))))
    return dict(schema="institutional-lab/archigos-score-coarsening/v1",
                source_sha256=SOURCE, prior_sha256=PRIOR, targets=list(TARGETS), windows=reports)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, required=True)
    args = cli.parse_args()
    actual = build(args.source)
    require(actual == json.loads((HERE / "report.json").read_bytes()))
    print("verified exact Archigos source, prior laws, and prior path scores")
    for name, window in actual["windows"].items():
        print(f"{name}: {window['n']} spells; four targets and both blend intervals matched")


if __name__ == "__main__":
    main()
