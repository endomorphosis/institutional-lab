"""Compare entry-only and entry-plus-return forecasts on frozen Archigos spells."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import warnings

from empirical.archigos_competing_risks import assay as risks
from empirical.archigos_joint_trajectories import assay as joint
from empirical.archigos_spell_clocks import assay as clock


@dataclass(frozen=True)
class Spell:
    obs: str
    state: int
    leader: str
    start: date
    end: date
    entry: str
    exit: str
    previous: int


def read_records(path):
    import pandas as pd

    if sha256(path.read_bytes()).hexdigest() != clock.SHA:
        raise ValueError("unexpected Archigos release or bytes")
    cols = ["obsid", "ccode", "leadid", "startdate", "enddate", "entry",
            "exit", "prevtimesinoffice"]
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=UnicodeWarning, module="pandas")
        data = pd.read_stata(path, columns=cols, convert_dates=False)
    return [
        Spell(o, int(c), p, date.fromisoformat(a), date.fromisoformat(b), i, e, int(n))
        for o, c, p, a, b, i, e, n in data[cols].itertuples(index=False, name=None)
    ]


def history(records):
    """Index all source rows, before filtering any forecast cohort or entry."""
    groups = defaultdict(list)
    seen = set()
    for s in records:
        if (not s.obs or s.obs in seen or not s.leader or s.previous < 0
                or s.entry not in clock.ENTRIES or s.exit not in clock.EXITS
                or not s.start <= s.end <= clock.RELEASE_END):
            raise ValueError("invalid or duplicate source spell")
        seen.add(s.obs)
        groups[s.state, s.leader].append(s)
    return {
        s.obs: sum(t.start < s.start and t.end <= s.start and t.exit != "Still in Office"
                   for t in group)
        for group in groups.values() for s in group
    }


def compare(training, evaluations, classify, support, fit):
    partitions = defaultdict(Counter)
    by_entry = defaultdict(Counter)
    for s in training:
        key = s.entry, classify(s)
        labels = support(s)
        partitions[key][labels] += 1
        by_entry[s.entry][labels] += 1
    split = {key: fit(counts) for key, counts in partitions.items()}
    baseline = {entry: fit(counts) for entry, counts in by_entry.items()}
    def evaluate(spells):
        groups = defaultdict(Counter)
        for s in spells:
            groups[s.entry, classify(s)][support(s)] += 1
        scores = {
            key: {label: joint.gap(baseline[key[0]], split.get(key, baseline[key[0]]), label)
                  for labels in counts for label in labels}
            for key, counts in groups.items()
        }

        def score(key, label):
            # An empty training cell uses the entry-only forecast.
            return scores[key][label]

        return {
            "overall": joint.summarize(groups, score, compatible_only=True),
            "by_cell": {
                f"{entry}/{status}": joint.summarize({(entry, status): counts}, score, compatible_only=True)
                for (entry, status), counts in groups.items()
            },
        }

    def display(law):
        # The nine legal trajectories define all joint probabilities;
        # the other sixteen coordinates are identically zero.
        keys = joint.VALID if fit is joint.fit else risks.CLASSES
        return {"/".join(k) if isinstance(k, tuple) else k: law[k] for k in keys}

    return {
        "train_n": {f"{entry}/{status}": sum(c.values()) for (entry, status), c in partitions.items()},
        "entry_only": {entry: display(law) for entry, law in baseline.items()},
        "entry_plus_return": {f"{e}/{status}": display(law) for (e, status), law in split.items()},
        "evaluation": {w: evaluate(rows) for w, rows in evaluations.items()},
    }


def report(records):
    records = list(records)
    observed = history(records)
    windows = {
        name: [s for s in records if lo <= s.start.year <= hi and s.entry in clock.STRATA]
        for name, (lo, hi) in clock.WINDOWS.items()
    }
    classifiers = {
        "dated_same_state_spell": lambda s: "return" if observed[s.obs] else "no_prior",
        "archive_counter": lambda s: "return" if s.previous else "no_prior",
    }
    out = {
        "schema": "institutional-lab/archigos-return-clock/v1",
        "source_url": clock.SOURCE, "source_sha256": clock.SHA,
        "archive_spells": len(records), "start_windows": clock.WINDOWS,
        "score": "Unnormalized multiclass Brier: entry-only minus entry-plus-return",
        "scope": "Retrospective spell predictions, not political effects or model defaults.",
        "counts_disagree_archive_wide": sum(observed[s.obs] != s.previous for s in records),
        "return_flag_disagreements": {
            name: sum(bool(observed[s.obs]) != bool(s.previous) for s in rows)
            for name, rows in {"whole_archive": records, **windows}.items()
        },
        "comparisons": {},
    }
    tasks = {
        **{str(y): (lambda s, y=y: risks.admissible(s.start, s.end, s.exit, y),
                    risks.probabilities)
           for y in clock.HORIZONS},
        "joint_1_5": (lambda s: joint.compatible(s.start, s.end, s.exit), joint.fit),
    }
    for tag, classify in classifiers.items():
        out["comparisons"][tag] = {
            target: compare(windows["training"], {w: windows[w] for w in ("held_out", "right_edge")},
                            classify, support, fit)
            for target, (support, fit) in tasks.items()
        }
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    print(json.dumps(report(read_records(args.source)), sort_keys=True, indent=2, default=str))
