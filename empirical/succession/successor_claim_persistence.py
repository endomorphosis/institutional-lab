"""Vary post-office claim survival without changing historical clocks or fiscal discount."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

from empirical.regional_tax_base.same_roll_levy_bounds import _exact
from empirical.succession.natural_ends import ROOT as TERMINALS, load as load_terminal
from empirical.succession.ruler_records import ROOT as REIGNS, load_extract

HERE = Path(__file__).resolve().parent
COVERAGE_SHA256 = "3da0f13d2c59c38372077d20cecec8c0a95260fd858ae45d102025154f892c29"
CAP, DISCOUNT, SHARE, GRID = 45, F(99, 100), F(9, 100), 1_000_000
PROBES = ("0", ".95", ".99", ".995", ".999", "1")


def exposure_counts(records, terminal, cap, max_gap):
    """Count implied covered periods by fiscal bin and age since departure."""
    records = tuple(records)
    by_key = {(r.polity, r.reign): r for r in records}
    observed = {(r.polity, r.reign) for r in records if r.terminal_observed}
    if (len(by_key) != len(records) or terminal.keys() != observed
            or any(type(v) is not int or not 0 <= v <= 1 for v in terminal.values())):
        raise ValueError("expected one binary code per observed ending")
    if type(cap) is not int or cap <= 0 or type(max_gap) is not int or max_gap not in (0, 1):
        raise ValueError("invalid fiscal cap or link screen")
    counts = {k: (Counter(), Counter()) for k in (0, 1)}
    accession = [r for r in records if r.first == r.accession]
    if not accession:
        raise ValueError("no accession cohort")
    for r in accession:
        h = min(cap, r.last-r.accession+1)
        k = terminal.get((r.polity, r.reign))
        if k is None or h == cap:
            continue
        new = by_key.get((r.polity, r.reign+1))
        linked = (new is not None and new.first == new.accession
                  and 0 <= new.accession-r.last <= max_gap)
        end = min(cap, h+new.last-r.last) if linked else h
        end_hi = end if linked and new.terminal_observed else cap
        for out, right in zip(counts[k], (end, end_hi), strict=True):
            out.update((t, t-h+1) for t in range(h, right))
    return len(accession), counts


def coefficients(hist, cap, discount, tail, n):
    """Coefficient of p**age; each occupied calendar period keeps fiscal q**t."""
    c = [F(0)]*cap
    for (t, age), count in hist.items():
        c[age] += count*discount**t
    return tuple(x*tail/n for x in c)


def polynomial(coeffs, p):
    total = F(0)
    for c in reversed(coeffs):
        total = p*total+c
    return total


def first_true_grid(predicate, grid=GRID):
    """Bracket a monotone comparison on a fixed integer probability grid."""
    if predicate(0):
        return {"status": "already_true_at_zero", "last_false": None, "first_true": 0}
    if not predicate(grid):
        return {"status": "not_true_at_one", "last_false": grid, "first_true": None}
    lo, hi = 0, grid
    while hi-lo > 1:
        mid = (lo+hi)//2
        if predicate(mid):
            hi = mid
        else:
            lo = mid
    return {"status": "bracketed", "last_false": lo, "first_true": hi}


def outcome(lo, hi, gain):
    if lo > gain:
        return "strict_restraint_for_all_completions"
    if hi < gain:
        return "strict_deviation_for_all_completions"
    if lo == hi == gain:
        return "tie_for_all_completions"
    return "no_uniform_strict_decision"


def sensitivity(case, records, terminal, tail, gain, max_gap):
    n, hist = exposure_counts(records, terminal, CAP, max_gap)
    c = {k: tuple(coefficients(h, CAP, DISCOUNT, tail, n) for h in hist[k]) for k in (0, 1)}
    start = tuple(map(_exact, case["cost_without_retention"]))
    expected = case["additional_cost_per_unit_share"]
    for code, name in ((0, "other_code"), (1, "close_family")):
        if tuple(map(sum, c[code])) != tuple(map(_exact, expected[name])):
            raise ArithmeticError("full survival does not reproduce the prior matched clock")
    both = tuple(tuple(a+b for a, b in zip(f, g, strict=True))
                 for f, g in zip(c[1], c[0], strict=True))
    if tuple(map(sum, both)) != tuple(map(_exact, expected["all_observed_codes"])):
        raise ArithmeticError("combined full-survival exposure does not match prior")
    b = tuple(map(sum, both))

    def bounds(p, recurring):
        return tuple(x+SHARE*(polynomial(cs, p) if recurring else p*total)
                     for x, cs, total in zip(start, both, b, strict=True))

    modes = {}
    for name, recurring in (("one_time_realization", False), ("per_period_survival", True)):
        probes = {}
        for probe in PROBES:
            lo, hi = bounds(F(probe), recurring)
            probes[probe] = {"loss_minus_gain_bounds": [lo-gain, hi-gain],
                             "outcome": outcome(lo, hi, gain)}
        thresholds = {}
        for label, idx, comparison in (("strict_restraint", 0, lambda cost: cost > gain),
                                        ("no_longer_strict_deviation", 1, lambda cost: cost >= gain)):
            thresholds[label] = first_true_grid(
                lambda i: comparison(bounds(F(i, GRID), recurring)[idx]))
        modes[name] = {"probes": probes, "grid_crossings": thresholds}
    return {"accession_reigns": n,
            "exposure_periods": {str(k): [sum(h.values()) for h in hist[k]] for k in (0, 1)},
            "one_time_strict_restraint_realization_threshold": (gain-start[0])/(SHARE*b[0]) if b[0] else None,
            "modes": modes}


def report():
    raw = (HERE/"successor_stake_coverage_report.json").read_bytes()
    if sha256(raw).hexdigest() != COVERAGE_SHA256:
        raise ValueError("matched coverage archive digest mismatch")
    prior = json.loads(raw)
    for key, path in (("reign_extract_sha256", REIGNS/"reigns.csv"),
                      ("terminal_extract_sha256", TERMINALS/"terminal_codes.csv")):
        if sha256(path.read_bytes()).hexdigest() != prior[key]:
            raise ValueError(f"{key} mismatch")
    records = load_extract()
    terminal = {key: kin for key, (_, kin) in load_terminal().items()}
    gain, tail = _exact(prior["immediate_gain"]), _exact(prior["stationary_public_tail"])
    cases = {name: sensitivity(prior["cases"]["45_bins_at_.99_"+name], records, terminal,
                               tail, gain, gap) for name, gap in (("same_or_next_year", 1), ("same_year", 0))}
    return {"schema": "institutional-lab/successor-claim-persistence/v1",
            "coverage_archive_sha256": COVERAGE_SHA256, "nominal_share": SHARE,
            "fiscal_discount": DISCOUNT, "cap": CAP, "gain": gain, "probability_grid": GRID,
            "scope": "Hypothetical financial survival; archived clocks do not measure enforcement.",
            "cases": cases}


if __name__ == "__main__":
    print(json.dumps(report(), default=str, sort_keys=True, indent=2))
