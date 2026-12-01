"""Landmark forecasts for Archigos spells still at risk after year one."""
import argparse
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

from empirical.archigos_competing_risks.assay import CLASSES, EVENTS
from empirical.archigos_spell_clocks.assay import SHA as ARCHIVE_SHA, STRATA, WINDOWS

ALIVE = "continuing"
LEGAL = frozenset([(k, k) for k in EVENTS] + [(ALIVE, k) for k in CLASSES])
SOURCE = Path(__file__).resolve().parents[1] / "archigos_joint_trajectories/report.json"
SOURCE_SHA = "049e1483c85ee13ebaa68b481071e6d7699082cd03b9a9440d0afb8609531744"


def read_source(path=SOURCE):
    data = path.read_bytes()
    if sha256(data).hexdigest() != SOURCE_SHA:
        raise ValueError("unexpected Archigos trajectory report bytes")
    return json.loads(data)


def decode(counts):
    """Project admissible trajectories to landmark membership and eligible labels."""
    if set(counts) != set(STRATA):
        raise ValueError("unexpected entry strata")
    for group in STRATA:
        for key, n in counts[group].items():
            paths = [tuple(s.split("→")) for s in key.split("|")]
            if type(n) is not int or n <= 0 or set(paths) - LEGAL or len(set(paths)) != len(paths):
                raise ValueError("invalid trajectory support or count")
            labels = frozenset(b for a, b in paths if a == ALIVE)
            can_be_absent = any(a != ALIVE for a, _ in paths)
            yield group, labels, can_be_absent, n


def forecast(totals, starts, *, normalize):
    """Use at-risk mass, or deliberately leave exit mass diluted by all starts."""
    alive = sum(totals.values())
    if not 0 < alive <= starts:
        raise ValueError("empty or invalid landmark training set")
    denom = alive if normalize else starts
    p = {k: F(totals[k], denom) for k in EVENTS}
    p[ALIVE] = 1 - sum(p.values())
    return p


def paired_gap(baseline, challenger, observed):
    return sum((baseline[k] - (k == observed))**2 - (challenger[k] - (k == observed))**2
               for k in CLASSES)


def evaluate(rows, gaps):
    """Paired score bounds including optional landmark membership.

    Given exactly k optional members, take the k smallest record-level minima
    (or k largest maxima). Those choices and their labels are attainable.
    Then optimize over k, evaluating the ratio with its own denominator.
    """
    fixed_n = 0
    fixed_min = fixed_max = F(0)
    optional_min, optional_max = [], []
    for group, labels, can_be_absent, n in rows:
        if not labels:
            continue
        values = [gaps[group][k] for k in labels]
        if can_be_absent:
            optional_min.extend([min(values)] * n)
            optional_max.extend([max(values)] * n)
        else:
            fixed_n += n
            fixed_min += min(values) * n
            fixed_max += max(values) * n
    if not fixed_n:
        raise ValueError("no guaranteed at-risk score denominator")
    possible_low, possible_high = [fixed_min / fixed_n], [fixed_max / fixed_n]
    for k, (lo, hi) in enumerate(zip(sorted(optional_min), sorted(optional_max, reverse=True), strict=True), 1):
        fixed_min += lo
        fixed_max += hi
        possible_low.append(fixed_min / (fixed_n + k))
        possible_high.append(fixed_max / (fixed_n + k))
    return dict(
        documented_at_risk_gap=[possible_low[0], possible_high[0]],
        completion_gap=[min(possible_low), max(possible_high)],
        optional_members_at_extrema=[possible_low.index(min(possible_low)),
                                     possible_high.index(max(possible_high))],
    )


def report(source):
    if (source["schema"] != "institutional-lab/archigos-joint-trajectories/v1"
            or source["source_sha256"] != ARCHIVE_SHA or source["horizons"] != [1, 5]
            or source["start_windows"] != {w: list(v) for w, v in WINDOWS.items()}
            or set(source["windows"]) != set(WINDOWS)):
        raise ValueError("unexpected trajectory report metadata")

    panels = {w: list(decode(source["windows"][w]["trajectory_counts"])) for w in WINDOWS}
    train_counts = {g: Counter() for g in STRATA}
    starts = Counter()
    for g, labels, absent, n in panels["training"]:
        starts[g] += n
        if labels:
            if len(labels) != 1 or absent:
                raise ValueError("unresolved landmark training")
            train_counts[g][next(iter(labels))] += n

    pool_counts = train_counts[STRATA[0]] + train_counts[STRATA[1]]
    pooled = forecast(pool_counts, sum(starts.values()), normalize=True)
    diluted = forecast(pool_counts, sum(starts.values()), normalize=False)
    split = {g: forecast(train_counts[g], starts[g], normalize=True) for g in STRATA}
    diluted_split = {g: forecast(train_counts[g], starts[g], normalize=False) for g in STRATA}

    comparisons = {
        "landmark_pooled_minus_landmark_entry": ({g: pooled for g in STRATA}, split),
        "all_start_diluted_pooled_minus_landmark_pooled": (
            {g: diluted for g in STRATA}, {g: pooled for g in STRATA}),
        "all_start_diluted_entry_minus_landmark_entry": (diluted_split, split),
    }
    gaps = {name: {g: {k: paired_gap(baseline[g], challenger[g], k) for k in CLASSES}
                  for g in STRATA}
            for name, (baseline, challenger) in comparisons.items()}
    results = {}
    for w, rows in panels.items():
        composition = {g: Counter(dict(known_early_exit=0, unresolved_membership=0,
                                       known_at_risk_resolved_end=0, known_at_risk_unresolved_end=0))
                       for g in STRATA}
        for g, labels, absent, n in rows:
            status = ("known_early_exit" if not labels else "unresolved_membership" if absent
                      else "known_at_risk_resolved_end" if len(labels) == 1
                      else "known_at_risk_unresolved_end")
            composition[g][status] += n
        at_risk = sum(c["known_at_risk_resolved_end"] + c["known_at_risk_unresolved_end"]
                      for c in composition.values())
        possible_extra = sum(c["unresolved_membership"] for c in composition.values())
        results[w] = dict(by_entry=composition, landmark_size_bounds=[at_risk, at_risk + possible_extra],
                          paired_brier_baseline_minus_challenger={
                              name: evaluate(rows, by_entry) for name, by_entry in gaps.items()})

    return dict(schema="institutional-lab/archigos-landmark/v1", archive_sha256=ARCHIVE_SHA,
                source_report_sha256=SOURCE_SHA, landmark_year=1, end_year=5,
                scope="Retrospective archive benchmark on selected entry types; no causal regime or simulator fit.",
                forecasts=dict(landmark_pooled=pooled, landmark_entry=split,
                               all_start_diluted_pooled=diluted, all_start_diluted_entry=diluted_split),
                windows=results)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, default=SOURCE)
    args = p.parse_args()
    print(json.dumps(report(read_source(args.source)), sort_keys=True, indent=2, default=str))
