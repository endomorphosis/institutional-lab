"""Frozen forecast comparisons for two archival deposition codings."""

from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
import json
from pathlib import Path

from .ruler_records import load_extract

ROOT = Path(__file__).resolve().parents[2] / "validation"
EXTRACT = ROOT / "succession_ruler_records" / "reigns.csv"
DESIGN = ROOT / "succession_label_transport" / "design.json"
SOURCE_SHA = "530eeae1cee2f606756b6d447d9a8a9deec9711008c4196535023356a96685f2"
DESIGN_SHA = "87a73b5f245165fa12efccb768eac3d0600b19e4d0121b4c0d516282da8a3cea"
CODINGS = ("authors_deposition", "dow_deposition")
HORIZON = 5
CUTOFFS = (1500, 1600, 1700)
CONTRASTS = ("pooled_to_label", "century_to_century_label")


def observed(record, coding):
    """Return a binary horizon outcome, not a label for censored records."""
    span = record.last - record.accession + 1
    if not record.terminal_observed and span < HORIZON:
        return None
    return int(bool(record.terminal_observed) and span <= HORIZON and bool(getattr(record, coding)))


def probabilities(train, coding):
    rows = [(record, observed(record, coding)) for record in train]
    n, hits = Counter(), Counter()
    for r, y in rows:
        if y is None:
            continue
        century = r.accession // 100
        label = r.initial_primogeniture
        for key in ((), ("label", label), ("century", century), ("joint", century, label)):
            n[key] += 1
            hits[key] += y
    if not n[()]:
        raise ValueError("no resolved training outcomes")
    return n[()], {key: Fraction(hits[key] + 1, total + 2) for key, total in n.items()}


def forecast(probs, row, by_century):
    century, label = row.accession // 100, row.initial_primogeniture
    if by_century:
        base_key, label_key = ("century", century), ("joint", century, label)
    else:
        base_key, label_key = (), ("label", label)
    baseline = probs.get(base_key, probs[()])
    return baseline, probs.get(label_key, baseline), base_key not in probs, label_key not in probs


def score_pair(baseline, informed, outcome):
    if outcome is None:
        a, b = (score_pair(baseline, informed, y)[0] for y in (0, 1))
        return min(a, b), max(a, b)
    gain = (baseline - informed) * (baseline + informed - 2 * outcome)
    return gain, gain


def scored(test, probs, coding, by_century):
    values = []
    for row in test:
        a, b, d0, d1 = forecast(probs, row, by_century)
        y = observed(row, coding)
        values.append((y, d0, d1, *score_pair(a, b, y)))
    return values


def summarize(rows):
    if not rows:
        raise ValueError("empty evaluation cohort")
    resolved = [v for v in rows if v[0] is not None]
    return {
        "n": len(rows),
        "resolved": len(resolved),
        "unresolved": len(rows) - len(resolved),
        "events_resolved": sum(v[0] for v in resolved),
        "base_fallback": sum(v[1] for v in rows),
        "label_fallback": sum(v[2] for v in rows),
        "resolved_mean_gain": (sum(v[3] for v in resolved) / len(resolved) if resolved else None),
        "paired_mean_gain_bounds": [sum(v[i] for v in rows) / len(rows) for i in (3, 4)],
    }


def polity_equal(metrics):
    resolved = [x["resolved_mean_gain"] for x in metrics if x["resolved_mean_gain"] is not None]
    return {
        "resolved_mean_gain": sum(resolved) / len(resolved) if resolved else None,
        "paired_mean_gain_bounds": [
            sum(x["paired_mean_gain_bounds"][i] for x in metrics) / len(metrics) for i in (0, 1)
        ],
    }


def by_polity(cohort):
    out = defaultdict(list)
    for row in cohort:
        out[row.polity].append(row)
    return dict(sorted(out.items()))


def evaluate(records):
    cohort = tuple(x for x in records if x.first == x.accession)
    groups = by_polity(cohort)
    if len(groups) < 2:
        raise ValueError("need multiple archival polities")
    if len({(x.polity, x.reign) for x in records}) != len(records):
        raise ValueError("duplicate reigns")
    if any(x.initial_primogeniture not in (0, 1) for x in cohort):
        raise ValueError("nonbinary archival label")
    out = {
        "source_sha256": SOURCE_SHA, "design_sha256": DESIGN_SHA, "horizon_bins": HORIZON,
        "accessions": len(cohort), "late_entry_excluded": len(records) - len(cohort),
        "polities": len(groups), "codings": {},
    }
    for coding in CODINGS:
        folds = {name: {} for name in CONTRASTS}
        all_scored = {name: [] for name in CONTRASTS}
        for polity, test in groups.items():
            n, probs = probabilities((x for x in cohort if x.polity != polity), coding)
            for k, name in enumerate(CONTRASTS):
                values = scored(test, probs, coding, bool(k))
                folds[name][str(polity)] = summarize(values) | {"train_resolved": n}
                all_scored[name].extend(values)
        lopo = {
            name: {
                "folds": fold,
                "reign_weighted": summarize(all_scored[name]),
                "polity_equal": polity_equal(list(fold.values())),
            } for name, fold in folds.items()
        }
        forward = {}
        for cutoff in CUTOFFS:
            n, probs = probabilities(
                (x for x in cohort if x.accession + HORIZON - 1 < cutoff), coding
            )
            later = by_polity(x for x in cohort if cutoff <= x.accession < cutoff + 100)
            parts = [scored(test, probs, coding, False) for test in later.values()]
            forward[str(cutoff)] = summarize([y for part in parts for y in part]) | {
                "train_resolved": n, "polities": len(later),
                "polity_equal": polity_equal([summarize(part) for part in parts]),
            }
        out["codings"][coding] = {"lopo": lopo, "forward": forward}
    return out


def pinned():
    for path, digest in ((EXTRACT, SOURCE_SHA), (DESIGN, DESIGN_SHA)):
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"source/design pin mismatch: {path.name}")
    return evaluate(load_extract(EXTRACT))


if __name__ == "__main__":
    print(json.dumps(pinned(), indent=2, sort_keys=True, default=str))
