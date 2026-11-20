"""Common-support diagnostics on archival labels, not causal identification."""

from collections import defaultdict
from fractions import Fraction
import json

from .ruler_records import counts, load_extract

CODINGS = ("authors_deposition", "dow_deposition")
HORIZON = 5
WINDOWS = (None, 100, 50, 25)


def overlap(records, window, horizon=HORIZON):
    """Exact weighted differences on strata with both labels observed at accession."""
    if window is not None and (type(window) is not int or window <= 0):
        raise ValueError("use None or a positive integer calendar window")
    if type(horizon) is not int or horizon <= 0:
        raise ValueError("horizon must be positive")
    strata = defaultdict(lambda: [[], []])
    for r in records:
        if r.first == r.accession:
            if r.initial_primogeniture not in (0, 1):
                raise ValueError("invalid archival label")
            strata[r.polity, r.accession // window if window else 0][
                r.initial_primogeniture].append(r)
    shared = {k: v for k, v in strata.items() if all(v)}
    n = [sum(len(v[i]) for v in strata.values()) for i in (0, 1)]
    kept = [sum(len(v[i]) for v in shared.values()) for i in (0, 1)]
    accum = {coding: [Fraction(0), Fraction(0)] for coding in CODINGS}
    weights = Fraction(0)
    detail = []
    for (polity, period), (no, yes) in sorted(shared.items()):
        weight = Fraction(len(no) * len(yes), len(no) + len(yes))
        weights += weight
        detail.append({"polity": polity, "calendar_start": period * window if window else None,
                       "n_label_0": len(no), "n_label_1": len(yes), "weight": weight})
        for coding in CODINGS:
            no_lo, no_hi = counts(no, coding, horizon)["bounds"]
            yes_lo, yes_hi = counts(yes, coding, horizon)["bounds"]
            accum[coding][0] += weight * (no_lo - yes_hi)
            accum[coding][1] += weight * (no_hi - yes_lo)
    return {
        "strata_with_accessions": len(strata), "shared_strata": len(shared),
        "shared_polities": len({k[0] for k in shared}),
        "accession_counts_label_0_1": n, "shared_counts_label_0_1": kept,
        "outside_shared_counts_label_0_1": [a-b for a, b in zip(n, kept)],
        "weighted_label_0_minus_1": {
            coding: [lo / weights, hi / weights] if weights else None
            for coding, (lo, hi) in accum.items()
        },
        "strata": detail,
    }


def evaluate(records):
    records = tuple(records)
    variants = {}
    for window in WINDOWS:
        estimate = overlap(records, window)
        # Drop each supported polity once. Removing a non-support polity cannot alter any weight.
        leave_one = {}
        for polity in sorted({x["polity"] for x in estimate["strata"]}):
            reduced = overlap((r for r in records if r.polity != polity), window)
            leave_one[polity] = reduced["weighted_label_0_minus_1"]
        label = "by_polity" if window is None else f"by_polity_x_{window}_calendar_year_bins"
        variants[label] = dict(estimate, leave_one_shared_polity_out=leave_one)
    return {"horizon_inclusive_calendar_year_bin": HORIZON, "variants": variants}


if __name__ == "__main__":
    print(json.dumps(evaluate(load_extract()), indent=2, sort_keys=True, default=str))
