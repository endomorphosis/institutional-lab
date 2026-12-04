"""Exact shrinkage curves for the frozen Archigos five-year return split."""

import argparse
from fractions import Fraction as F
import json
from pathlib import Path

from empirical.archigos_competing_risks import assay as risks
from empirical.archigos_return_clock import assay as prior
from empirical.archigos_return_routing import assay as routing
from empirical.archigos_spell_clocks import assay as clock


def coefficients(base, corrected, labels):
    if not labels or any(y not in risks.CLASSES for y in labels):
        raise ValueError("need a nonempty set of admissible labels")
    d = {k: corrected[k] - base[k] for k in risks.CLASSES}
    b = sum(v*v for v in d.values())
    intercept = sum(d[k]*base[k] for k in risks.CLASSES)
    slopes = [2 * (d[y] - intercept) for y in labels]
    return min(slopes), max(slopes), b


def curve_rows(triples):
    n = unresolved = 0
    lo = hi = b = F(0)
    for base, corrected, supported in triples:
        l, u, q = coefficients(base, corrected, supported)
        lo += l
        hi += u
        b += q
        unresolved += len(supported) != 1
        n += 1
    if not n:
        raise ValueError("empty evaluation cohort")
    lo, hi, b = lo/n, hi/n, b/n

    def interval(w):
        return [w*lo - w*w*b, w*hi - w*w*b]

    return {
        "n": n,
        "unresolved": unresolved,
        "lower_slope": lo,
        "upper_slope": hi,
        "curvature_magnitude": b,
        "strict_lower_gain": _positive_weights(lo, b),
        "strict_upper_gain": _positive_weights(hi, b),
        "best_lower_gain_weight_in_hindsight": min(F(1), max(F(0), lo/(2*b))) if b else F(0),
        "full_split_gain_bounds": interval(F(1)),
        "half_split_gain_bounds": interval(F(1, 2)),
    }


def _positive_weights(a, b):
    # Strictly positive weights in (0, 1] with w * (a - b*w) > 0.
    if a <= 0:
        return None
    if b == 0 or a > b:
        return {"upper": F(1), "upper_included": True}
    return {"upper": a/b, "upper_included": False}


def _intersection(sets):
    if any(x is None for x in sets):
        return None
    upper = min(x["upper"] for x in sets)
    return {"upper": upper, "upper_included": all(
        x["upper_included"] for x in sets if x["upper"] == upper
    )}


def report(records):
    records = list(records)
    history = prior.history(records)
    windows = {k: [s for s in records if lo <= s.start.year <= hi and s.entry in clock.STRATA]
               for k, (lo, hi) in clock.WINDOWS.items()}
    base, full = routing.fit(windows["training"], history)
    groups = {}
    for window, spells in windows.items():
        if window == "training":
            continue
        groups[window] = {}
        for key in routing.DEFINITIONS:
            triples = []
            for s in spells:
                dated, counter = routing.status(s, history)
                flag = dated if key == "dated" else counter
                ref = base[s.entry]
                triples.append((ref, full.get((key, s.entry, flag), ref), routing.support(s)))
            groups[window][key] = curve_rows(triples)
    return {
        "schema": "institutional-lab/archigos-return-shrinkage/v1",
        "source_url": clock.SOURCE,
        "source_sha256": clock.SHA,
        "training_spells": len(windows["training"]),
        "windows": clock.WINDOWS,
        "endpoint": "inclusive fifth anniversary, five-coordinate Brier gain versus entry-only",
        "weight_intervals": "open at zero; null if no positive weight qualifies",
        "scope": "conditional archive completions and hindsight sensitivity, not selected out-of-sample weights",
        "evaluation": groups,
        "common_strict_lower_gain_by_window": {name: _intersection(
            [v["strict_lower_gain"] for v in options.values()]
        ) for name, options in groups.items()},
        "common_strict_lower_gain_across_all": _intersection(
            [v["strict_lower_gain"] for options in groups.values() for v in options.values()]
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output", type=Path, help="new path, never overwritten")
    args = parser.parse_args()
    payload = json.dumps(report(prior.read_records(args.source)),
                         default=str, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(payload, end="")
    else:
        with args.output.open("x") as handle:
            handle.write(payload)


if __name__ == "__main__":
    main()
