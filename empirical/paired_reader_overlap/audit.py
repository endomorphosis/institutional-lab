"""Exact descriptive audit of the index cohort in Martiniussen et al. Fig. 2."""

import csv
import json
from fractions import Fraction
from pathlib import Path


SOURCE = Path(__file__).with_name("figure2_index.csv")
FIELDS = (
    "initial_positive_readers", "index_exams", "recalled_index",
    "index_screen_detected", "interval_after_index_negative",
    "interval_after_dismissal", "interval_after_recall",
)


def overlap(neither, one, both):
    """Compare observed joint frequency with the pooled-marginal ceiling."""
    if any(type(x) is not int or x < 0 for x in (neither, one, both)):
        raise ValueError("counts must be nonnegative integers")
    n = neither + one + both
    if not n:
        raise ValueError("empty cohort")
    m = one + 2 * both
    seen = Fraction(both, n)
    ceiling = Fraction(m, 2*n)**2
    return {
        "cases": n,
        "initial_flags_0_1_2": [neither, one, both],
        "pooled_positive_readings": m,
        "observed_both_fraction": seen,
        "upper_endpoint_under_pooled_marginal_independence": ceiling,
        "observed_minus_upper_endpoint": seen - ceiling,
        "cross_multiplied_margin": 4*n*both - m*m,
        "upper_endpoint_rules_out_exact_independent_fit": seen > ceiling,
    }


def audit(path=SOURCE):
    with Path(path).open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if tuple(reader.fieldnames or ()) != FIELDS:
            raise ValueError("unexpected index table schema")
        rows = [tuple(int(row[k]) for k in FIELDS) for row in reader]
    if [r[0] for r in rows] != [0, 1, 2]:
        raise ValueError("expected exactly zero, one, two initial flag rows")
    all_cases, at_screen, interval = [], [], []
    for flags, total, recall, index, negative, dismissed, after_recall in rows:
        if min(total, recall, index, negative, dismissed, after_recall) < 0:
            raise ValueError("negative figure count")
        if flags == 0:
            valid = recall == index == dismissed == after_recall == 0 and negative <= total
        else:
            valid = (negative == 0 and index + after_recall <= recall <= total
                     and dismissed <= total - recall)
        if not valid:
            raise ValueError("figure strata do not reconcile")
        all_cases.append(total)
        at_screen.append(index)
        interval.append(negative + dismissed + after_recall)
    if (sum(all_cases), sum(at_screen), sum(interval), sum(r[2] for r in rows)) != (
        487118, 3024, 911, 19780
    ):
        raise ValueError("figure counts do not reconcile with published text totals")
    diagnosed = [x+y for x, y in zip(at_screen, interval)]
    other = [x-y for x, y in zip(all_cases, diagnosed)]
    return {
        "scope": "Observed aggregate cohort; exact fit check, not statistical inference or a clinical rule evaluation.",
        "source_doi": "10.1007/s00330-022-08711-9",
        "source_figure": 2,
        "index_period": "2006–2017",
        "subsequent_screen_cohort_excluded": True,
        "all_index_cases": overlap(*all_cases),
        "index_screen_detected_only": overlap(*at_screen),
        "interval_diagnosis_only": overlap(*interval),
        "index_screen_or_interval_diagnosis": overlap(*diagnosed),
        "neither_recorded_index_nor_interval_diagnosis": overlap(*other),
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True, default=str))
