"""Re-run the fixed exit-conditional score with an exact membership DP."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from empirical.archigos_score_coarsening.independent import (
    CONT, EVENTS, PRIOR, SOURCE, WINDOWS, fit, read_records, support,
)

COARSENING = "6b8c4020a806ced863c8aaec54407e22142bc5e0e8056313e70eaafc356a6b7c"


def check(ok):
    if not ok:
        raise ValueError("independent exit-only comparison failed")


def pinned(path, digest):
    raw = path.read_bytes()
    check(sha256(raw).hexdigest() == digest)
    return raw


def conditioned(law):
    mass = {e: sum(v for (_, last), v in law.items() if last == e) for e in EVENTS}
    total = sum(mass.values())
    check(total > 0)
    return {e: mass[e]/total for e in EVENTS}


def build(path):
    prior = json.loads(pinned(HERE.parent / "archigos_joint_trajectories" / "report.json", PRIOR))
    coarse = json.loads(pinned(HERE.parent / "archigos_score_coarsening" / "report.json", COARSENING))
    check(coarse["source_sha256"] == prior["source_sha256"] == SOURCE)
    check(coarse["prior_sha256"] == PRIOR)
    cohorts = {key: [] for key in WINDOWS}
    raw = read_records(path)
    check(len(raw) == len({row[0] for row in raw}) == prior["archive_spells"])
    for _, _, start, end, entry, kind in raw:
        if entry in ("Regular", "Irregular"):
            for key, (lo, hi) in WINDOWS.items():
                if lo <= start.year <= hi:
                    cohorts[key].append((entry, support(start, end, kind)))
                    break
    gaps = {}
    for entry in ("Regular", "Irregular"):
        a, b = fit([p for g, p in cohorts["training"] if g == entry])
        for law, label in ((a, "coherent"), (b, "independent_conditioned")):
            old = prior["laws"][entry][label]["mass"]
            check({"→".join(k): v for k,v in law.items() if v}
                  == {k: Q(v) for k,v in old.items() if Q(v)})
        a, b = conditioned(a), conditioned(b)
        gaps[entry] = {observed: sum((b[e] - (e == observed))**2 -
                                      (a[e] - (e == observed))**2 for e in EVENTS)
                       for observed in EVENTS}
    windows = {}
    for name, rows in cohorts.items():
        fixed = cont = optional = 0
        dp = {0: (Q(), Q())}
        for entry, paths in rows:
            outcome = {x[1] for x in paths}
            scores = {gaps[entry][k] for k in outcome - {CONT}}
            choices = [(1, v) for v in scores]
            if CONT in outcome:
                choices += [(0, Q())]
                optional += bool(scores)
                cont += not scores
            else:
                fixed += 1
            follow = {}
            for n, (lo, hi) in dp.items():
                for delta, diff in choices:
                    m = n+delta
                    u, v = lo+diff, hi+diff
                    if m in follow:
                        a, b = follow[m]
                        u, v = min(a, u), max(b, v)
                    follow[m] = (u, v)
            dp = follow
        check(sorted(dp) == list(range(fixed, fixed+optional+1)))
        ratios = {n: (a/n, b/n) for n, (a, b) in sorted(dp.items()) if n > 0}
        extremes = [min(v[0] for v in ratios.values()), max(v[1] for v in ratios.values())] if ratios else None
        windows[name] = dict(
            n=len(rows), fixed_exit=fixed, fixed_continuing=cont, optional_exit=optional,
            empty_possible=0 in dp,
            unconditional_gap=coarse["windows"][name]["targets"]["cause_at_five"]["paired_gap"],
            paired_gap=list(map(str, extremes)) if extremes else None,
            attaining_exit_counts=[[n for n, v in ratios.items() if v[i] == e]
                                   for i, e in enumerate(extremes)] if extremes else [[], []],
            by_exit_n=[dict(exit_n=n, paired_gap=list(map(str, values))) for n, values in ratios.items()])
    return dict(schema="institutional-lab/archigos-exit-only/v1", source_sha256=SOURCE,
                prior_sha256=PRIOR, coarsening_sha256=COARSENING, windows=windows)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, required=True)
    opt = cli.parse_args()
    out = build(opt.source)
    check(out == json.loads((HERE / "report.json").read_bytes()))
    print("verified exact Archigos source and two prior reports, no refit")
    for name, data in out["windows"].items():
        print(f"{name}: {data['fixed_exit']} fixed exits, {data['optional_exit']} optional exits, "
              f"{len(data['by_exit_n'])} positive-denominator intervals matched; "
              f"attainers={data['attaining_exit_counts']}")


if __name__ == "__main__":
    main()
