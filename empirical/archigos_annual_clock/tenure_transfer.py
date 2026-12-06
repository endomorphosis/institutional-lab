"""Retrospective transfer of the frozen Archigos tenure-exposure bounds."""
import argparse
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

from empirical.archigos_competing_risks.assay import admissible
from empirical.archigos_spell_clocks import assay as clock

from .tenure_exposure import classify

PRIOR = Path(__file__).with_name("tenure_exposure_report.json")
PRIOR_SHA = "9291f6ce9c0b9ba8c9743dd37a15fba1569abfdd91592afa289077de32519cbb"


def compatible_paid_counts(start, end, exit_type):
    """One absorbing continuation path and a shared count of paid anniversaries."""
    supports = [admissible(start, end, exit_type, y) for y in range(1, 6)]
    result = tuple(n for n in range(6) if all(
        ("continuing" in opts if y <= n else any(k != "continuing" for k in opts))
        for y, opts in enumerate(supports, 1)))
    if not result:
        raise ValueError("spell has no compatible continuing-anniversary count")
    return result


def summarize(counts, prior, gain):
    n = sum(counts.values())
    if n <= 0:
        raise ValueError("empty cohort")
    yearly = []
    for year in range(1, 6):
        yearly.append([sum(c for paths, c in counts.items() if paths[i] >= year)
                       for i in (0, -1)])
    scenarios = []
    for s in prior["scenarios"]:
        d = F(s["discount"])
        amounts = [sum(d**y for y in range(1, k+1)) for k in range(6)]
        lo, hi = (sum(c * amounts[paths[i]] for paths, c in counts.items()) / n
                  for i in (0, -1))
        predicted = s["two_horizon_pv"]
        lower, upper = F(predicted["lower"]), F(predicted["upper"])
        base = F(s["constant_annual_pv"])
        if hi < lower:
            status = "archive_range_below_frozen_band"
        elif lo > upper:
            status = "archive_range_above_frozen_band"
        elif lower <= lo and hi <= upper:
            status = "all_archive_completions_in_frozen_band"
        else:
            status = "intervals_overlap_but_full_coverage_not_established"
        scenarios.append(dict(discount=d, archival_pv=[lo, hi],
                              frozen_band=[lower, upper], frozen_constant=base,
                              archive_minus_constant=[lo-base, hi-base], comparison=status,
                              archive_gain_class=classify(lo, hi, gain),
                              prior_gain_class=s["bounded_gain_example"]))
    return dict(n=n, unresolved=sum(c for paths, c in counts.items() if len(paths) > 1),
                continuation_count_bounds=yearly, scenarios=scenarios)


def evaluate(source, prior_path=PRIOR):
    raw = Path(prior_path).read_bytes()
    if sha256(raw).hexdigest() != PRIOR_SHA:
        raise ValueError("frozen exposure report hash mismatch")
    prior = json.loads(raw)
    raw_records = clock.read_records(source)
    groups = {w: {entry: Counter() for entry in clock.STRATA} for w in clock.WINDOWS}
    seen = set()
    for oid, _, start, end, entry, exit_type in raw_records:
        if (not oid or oid in seen or entry not in clock.ENTRIES or exit_type not in clock.EXITS
                or not start <= end <= clock.RELEASE_END):
            raise ValueError("invalid archive spell")
        seen.add(oid)
        if entry in clock.STRATA:
            for name, (lo, hi) in clock.WINDOWS.items():
                if lo <= start.year <= hi:
                    groups[name][entry][compatible_paid_counts(start, end, exit_type)] += 1
                    break
    gain = F(prior["example_immediate_gain"])
    windows = {w: {g: summarize(c, prior["rows"][g], gain) for g, c in found.items()}
               for w, found in groups.items()}
    for entry, r in windows["training"].items():
        for key, index in (("one_year_continuation", 0), ("five_year_continuation", 4)):
            if not all(F(k, r["n"]) == F(prior["rows"][entry][key])
                       for k in r["continuation_count_bounds"][index]):
                raise ValueError("training anniversaries no longer match frozen forecast")
    return dict(schema="institutional-lab/archigos-tenure-transfer/v1",
                source_sha256=clock.SHA, prior_sha256=PRIOR_SHA, gain=gain, windows=windows,
                scope="Previously inspected archive cohort continuation; modeled discounted unit "
                      "weights only, not historical payments or transferable regime parameters.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    args = p.parse_args()
    print(json.dumps(evaluate(args.source), sort_keys=True, indent=2, default=str))
