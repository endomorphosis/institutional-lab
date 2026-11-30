"""Frozen competing-risk forecasts and paired ambiguity bounds on Archigos."""
import argparse
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path

from empirical.archigos_spell_clocks import assay as prior

EVENTS = ("regular_exit", "irregular_exit", "foreign_exit", "other_exit")
CLASSES = (*EVENTS, "continuing")
CODE = {
    "Regular": "regular_exit", "Irregular": "irregular_exit", "Foreign": "foreign_exit",
    "Natural Death": "other_exit", "Retired Due to Ill Health": "other_exit", "Suicide": "other_exit",
}


def admissible(start, end, exit_type, years):
    """Possible terminal classes or continuation at the exact anniversary."""
    if end < start or exit_type not in prior.EXITS:
        raise ValueError("invalid spell")
    horizon = prior.anniversary(start, years)
    if end > horizon or (exit_type == "Still in Office" and end == horizon):
        return ("continuing",)
    if exit_type == "Still in Office":
        return CLASSES
    if exit_type == "Unknown":
        return EVENTS
    return (CODE[exit_type],)


def probabilities(counts):
    n = sum(counts.values())
    if not n or any(len(k) != 1 for k in counts):
        raise ValueError("training classes must be resolved and nonempty")
    return {k: F(counts[k,], n) for k in CLASSES}


def onehot_gap(pooled, split, observed):
    return {k: (pooled[k]-(k == observed))**2-(split[k]-(k == observed))**2
            for k in CLASSES}


def paired_score(groups, pooled, split):
    n = unresolved = 0
    low = high = F(0)
    class_known = Counter()
    for g, counts in groups.items():
        candidate = {label: onehot_gap(pooled, split[g], label) for label in CLASSES}
        for support, count in counts.items():
            if not support or any(k not in CLASSES for k in support):
                raise ValueError("invalid admissible classes")
            n += count
            gaps = [sum(candidate[k].values()) for k in support]
            low += count*min(gaps)
            high += count*max(gaps)
            if len(support) == 1:
                for k, v in candidate[support[0]].items():
                    class_known[k] += count*v
            else:
                unresolved += count
    if not n:
        raise ValueError("empty evaluation cohort")
    return dict(
        spells=n, unresolved=unresolved, brier_gap_pooled_minus_entry=[low/n, high/n],
        class_contributions={k: F(class_known[k], n) for k in CLASSES} if not unresolved else None,
    )


def report(records):
    cohorts = {w: [] for w in prior.WINDOWS}
    ids = set()
    for row in records:
        key, _, start, end, entry, exit_type = row
        if (not key or key in ids or entry not in prior.ENTRIES or exit_type not in prior.EXITS
                or not start <= end <= prior.RELEASE_END):
            raise ValueError("invalid or duplicate source spell")
        ids.add(key)
        if entry in prior.STRATA:
            for w, (low, high) in prior.WINDOWS.items():
                if low <= start.year <= high:
                    cohorts[w].append((start, end, entry, exit_type))
                    break
    cuts = []
    for years in prior.HORIZONS:
        counts = {}
        for w, cohort in cohorts.items():
            counts[w] = {g: Counter() for g in prior.STRATA}
            for start, end, g, exit_type in cohort:
                counts[w][g][admissible(start, end, exit_type, years)] += 1
        train = counts["training"]
        pooled = probabilities(train["Regular"]+train["Irregular"])
        split = {g: probabilities(train[g]) for g in prior.STRATA}
        results = {}
        for w, window in counts.items():
            results[w] = dict(
                by_entry={g: {"|".join(labels): n for labels, n in group.items()} for g, group in window.items()},
                comparison=paired_score(window, pooled, split),
            )
        cuts.append(dict(years=years, frozen_pooled=pooled, frozen_by_entry=split, windows=results))
    return dict(
        schema="institutional-lab/archigos-competing-risks/v1", source_url=prior.SOURCE, source_sha256=prior.SHA,
        archive_spells=len(ids), classes=CLASSES, start_windows=prior.WINDOWS,
        score="Unnormalized multiclass Brier, sum across five one-hot coordinates",
        scope="Chronological retrospective archive benchmark; no regime or causal calibration.",
        cuts=cuts,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    args = p.parse_args()
    print(json.dumps(report(prior.read_records(args.source)), sort_keys=True, indent=2, default=str))
