"""One-year-fitted annual succession clock on the frozen Archigos trajectory panel."""
import hashlib
import json
from collections import Counter
from fractions import Fraction as F
from pathlib import Path

from empirical.archigos_joint_trajectories.assay import (
    CLASSES, EVENTS, FULL, VALID, fit, gap, margins, summarize,
)

ARCHIVE = Path(__file__).resolve().parents[1] / "archigos_joint_trajectories/report.json"
ARCHIVE_SHA = "049e1483c85ee13ebaa68b481071e6d7699082cd03b9a9440d0afb8609531744"


def constant_path(first):
    """Apply the same conditional first-year cause probabilities for five years."""
    if set(first) != set(CLASSES) or any(type(x) not in (F, int) or x < 0 for x in first.values()):
        raise ValueError("invalid one-year competing probabilities")
    if sum(first.values()) != 1:
        raise ValueError("one-year probabilities must sum to one")
    continuing = F(first["continuing"])
    result = dict.fromkeys(FULL, F(0))
    for event in EVENTS:
        result[event, event] = F(first[event])
        result["continuing", event] = first[event] * sum(continuing**j for j in range(1, 5))
    result["continuing", "continuing"] = continuing**5
    return result


def load_window(window):
    """Use one trajectory per observed spell and one common support per incomplete spell."""
    groups = {}
    for entry, cells in window["trajectory_counts"].items():
        counts = Counter()
        for key, n in cells.items():
            support = tuple(sorted(tuple(path.split("→")) for path in key.split("|")))
            if (not support or len(set(support)) != len(support)
                    or any(path not in VALID for path in support)
                    or type(n) is not int or n <= 0 or support in counts):
                raise ValueError("invalid archived trajectory count/support")
            counts[support] = n
        groups[entry] = counts
    return groups


def evaluate(path=ARCHIVE):
    raw = Path(path).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != ARCHIVE_SHA:
        raise ValueError("frozen Archigos trajectory archive hash mismatch")
    src = json.loads(raw)
    groups = {name: load_window(window) for name, window in src["windows"].items()}
    coherent = {entry: fit(counts) for entry, counts in groups["training"].items()}
    constant = {entry: constant_path(margins(law)[0]) for entry, law in coherent.items()}

    law_report = {}
    for entry, empirical in coherent.items():
        archive = src["laws"][entry]["coherent"]["mass"]
        if empirical != {tuple(k.split("→")): F(v) for k, v in archive.items()}:
            raise ValueError("training counts and archived coherent law disagree")
        law_report[entry] = {}
        for name, law in (("constant_annual", constant[entry]), ("two_horizon", empirical)):
            law_report[entry][name] = {
                "mass": {"→".join(k): v for k, v in law.items()},
                "one_year": margins(law)[0], "five_year": margins(law)[1],
            }

    comparisons = {}
    for window, counts in groups.items():
        for entry in counts:
            if entry not in coherent:
                raise ValueError("unfitted entry group")
        paired = {entry: {k: gap(constant[entry], coherent[entry], k) for k in VALID}
                  for entry in counts}
        def score(entry, k):
            return paired[entry][k]

        comparison = summarize(counts, score, compatible_only=True)
        comparison["by_entry"] = {entry: summarize({entry: c}, score, compatible_only=True)
                                  for entry, c in counts.items()}
        comparisons[window] = comparison
    return dict(schema="institutional-lab/archigos-annual-clock/v1", archive_sha256=digest,
                source_sha256=src["source_sha256"], laws=law_report,
                constant_minus_two_horizon_joint_brier=comparisons,
                scope="Previously inspected effective-leader cohorts, one-year-only constant annual "
                      "clock versus fitted one- and five-year absorbing law; no model settings changed.")


if __name__ == "__main__":
    print(json.dumps(evaluate(), sort_keys=True, indent=2, default=str))
