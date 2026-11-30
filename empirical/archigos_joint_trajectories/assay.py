"""Coherent nested one- and five-year forecasts of effective leadership spells."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

from empirical.archigos_competing_risks import assay as prior
from empirical.archigos_spell_clocks import assay as clock

CLASSES, EVENTS = prior.CLASSES, prior.EVENTS
FULL = tuple(product(CLASSES, repeat=2))
VALID = tuple((a, b) for a, b in FULL if a == "continuing" or a == b)


def compatible(start, end, exit_type):
    by1 = prior.admissible(start, end, exit_type, 1)
    by5 = prior.admissible(start, end, exit_type, 5)
    result = tuple((a, b) for a, b in VALID if a in by1 and b in by5)
    if not result:
        raise ValueError("no coherent trajectory")
    return result


def margins(cells):
    return tuple({k: sum(v for pair, v in cells.items() if pair[i] == k) for k in CLASSES}
                 for i in range(2))


def coherent_from_margins(first, last):
    """There is exactly one absorbing law for nested event-type marginals."""
    if any(set(p) != set(CLASSES) or sum(p.values()) != 1 or min(p.values()) < 0 for p in (first, last)):
        raise ValueError("invalid probability margins")
    result = dict.fromkeys(FULL, F(0))
    for k in EVENTS:
        result[k, k] = first[k]
        result["continuing", k] = last[k]-first[k]
    result["continuing", "continuing"] = last["continuing"]
    if min(result.values()) < 0 or margins(result) != (first, last):
        raise ValueError("incompatible absorbing margins")
    return result


def fit(counts):
    n = sum(counts.values())
    if n <= 0 or any(len(s) != 1 for s in counts):
        raise ValueError("unresolved or empty trajectory training")
    return {p: F(counts[p,], n) for p in FULL}


def product_laws(coherent):
    a, b = margins(coherent)
    joint = coherent_from_margins(a, b)
    if joint != coherent:
        raise ValueError("training path distribution must be absorbing")
    prod = {k: a[k[0]]*b[k[1]] for k in FULL}
    normalizer = sum(prod[k] for k in VALID)
    if normalizer <= 0:
        raise ValueError("product assigns no mass to valid trajectories")
    restricted = {k: prod[k]/normalizer if k in VALID else F(0) for k in FULL}
    return {"coherent": joint, "independent": prod, "independent_conditioned": restricted}


def gap(p, q, observed):
    return sum((p[k]-(k == observed))**2-(q[k]-(k == observed))**2 for k in p)


def summarize(groups, score, *, compatible_only):
    n = unresolved = 0
    lo = hi = F(0)
    for g, counts in groups.items():
        for paths, count in counts.items():
            candidates = paths if compatible_only else tuple(product(*(sorted({p[i] for p in paths}) for i in (0, 1))))
            values = [score(g, path) for path in candidates]
            n += count
            unresolved += count*(len(paths) > 1)
            lo += count*min(values)
            hi += count*max(values)
    if not n:
        raise ValueError("empty trajectory evaluation")
    return dict(n=n, unresolved=unresolved, paired_gap=[lo/n, hi/n])


def report(records):
    seen = set()
    groups = {w: {g: Counter() for g in clock.STRATA} for w in clock.WINDOWS}
    for obs, _, start, end, entry, exit_type in records:
        if (not obs or obs in seen or entry not in clock.ENTRIES or exit_type not in clock.EXITS
                or not start <= end <= clock.RELEASE_END):
            raise ValueError("invalid or duplicate source spell")
        seen.add(obs)
        if entry in clock.STRATA:
            for w, (lo, hi) in clock.WINDOWS.items():
                if lo <= start.year <= hi:
                    groups[w][entry][compatible(start, end, exit_type)] += 1
                    break
    train = groups["training"]
    laws = {g: product_laws(fit(train[g])) for g in clock.STRATA}
    pooled = margins(fit(train["Regular"]+train["Irregular"]))
    split = {g: margins(v["coherent"]) for g, v in laws.items()}

    marginal_gaps = {g: {k: sum(gap(pooled[i], split[g][i], k[i]) for i in (0, 1))/2
                         for k in FULL} for g in clock.STRATA}
    results = {}
    for w, window in groups.items():
        scores = {}
        for name in ("independent", "independent_conditioned"):
            cached = {g: {k: gap(laws[g][name], laws[g]["coherent"], k) for k in VALID} for g in clock.STRATA}
            scores[name] = summarize(window, lambda g, k: cached[g][k], compatible_only=True)
        sizes = Counter()
        for counts in window.values():
            for paths, count in counts.items():
                sizes[len(paths)] += count
        results[w] = dict(
            completion_size_counts=dict(sizes),
            trajectory_counts={g: {"|".join("→".join(k) for k in s): n for s, n in c.items()} for g, c in window.items()},
            trajectory_brier_baseline_minus_coherent=scores,
            average_marginal_brier_pooled_minus_entry={
                "coupled": summarize(window, lambda g, k: marginal_gaps[g][k], compatible_only=True),
                "uncoupled_relaxation": summarize(window, lambda g, k: marginal_gaps[g][k], compatible_only=False),
            },
        )
    return dict(
        schema="institutional-lab/archigos-joint-trajectories/v1", source_url=clock.SOURCE,
        source_sha256=clock.SHA, archive_spells=len(seen), horizons=[1, 5], start_windows=clock.WINDOWS,
        scope="Frozen entry-specific joint laws. Retrospective, no causal or simulator calibration claim.",
        valid_trajectory_count=len(VALID), score_coordinate_count=len(FULL),
        laws={g: {name: {"mass": {"→".join(k): p for k, p in dist.items()},
                          "impossible_mass": sum(p for k, p in dist.items() if k not in VALID),
                          "marginals": margins(dist)}
                  for name, dist in items.items()}
              for g, items in laws.items()},
        windows=results,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    args = p.parse_args()
    print(json.dumps(report(clock.read_records(args.source)), sort_keys=True, indent=2, default=str))
