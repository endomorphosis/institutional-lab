"""Composition sensitivity of the 9% successor-claim clock comparison."""
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json

from empirical.succession import successor_claim_persistence as clock
from empirical.succession import successor_collection_delay as delay
from empirical.succession.successor_stake_coverage import matched_clocks

DELAY_SHA256 = "b8c4ef4595bd20ff782eb758566da644348d3041297531573335ab63ff28d626"
DELAY_FILE = "successor_collection_delay_report.json"


def weighted(groups, weight):
    """Return matched endpoints under normalized nonnegative group weights."""
    groups = list(groups)
    weights = [weight(g) for g in groups]
    if not weights or any(w < 0 for w in weights) or sum(weights) <= 0:
        raise ValueError("group weights need positive total mass")
    out = {}
    for d in delay.DELAYS:
        key = str(d)
        out[key] = {}
        for mode in delay.MODES:
            pairs = [g["delays"][key]["policies"][mode]["loss_minus_gain_bounds"] for g in groups]
            if any(lo > hi for lo, hi in pairs):
                raise ValueError("reversed completion endpoints")
            lo, hi = [sum((w*p[i] for w, p in zip(weights, pairs, strict=True)), F(0))/sum(weights)
                      for i in (0, 1)]
            out[key][mode] = dict(loss_minus_gain_bounds=[lo, hi],
                                  outcome=clock.outcome(lo, hi, 0))
    return out


def landmarks(cases):
    """First loss of the strict lower-margin guarantee; no re-entry allowed."""
    row = {}
    for mode in delay.MODES:
        lower = [cases[str(d)][mode]["loss_minus_gain_bounds"][0] for d in delay.DELAYS]
        if any(a < b for a, b in zip(lower, lower[1:])):
            raise ArithmeticError("longer delay raised the lower margin")
        good = [d for d, x in zip(delay.DELAYS, lower, strict=True) if x > 0]
        row[mode] = max(good) if good else None
    return row


def panel(records, terminal, first, tail, gain, gap, original):
    by_polity = defaultdict(list)
    for r in records:
        by_polity[r.polity].append(r)
    groups = {}
    for key, rows in sorted(by_polity.items()):
        if not any(r.first == r.accession for r in rows):
            continue
        local_terminal = {(r.polity, r.reign): terminal[(r.polity, r.reign)]
                          for r in rows if r.terminal_observed}
        case = matched_clocks(rows, local_terminal, clock.CAP, clock.DISCOUNT,
                              first, tail, gain, allow_next_year=bool(gap))
        groups[key] = delay.sensitivity(case, rows, local_terminal, tail, gain, gap)
    if len(groups) < 2 or sum(r["accession_reigns"] for r in groups.values()) != original["accession_reigns"]:
        raise ArithmeticError("archive cohort does not reconcile")
    reign_weight = lambda g: g["accession_reigns"]
    balanced = weighted(groups.values(), lambda _: 1)
    pooled = weighted(groups.values(), reign_weight)
    for d, modes in pooled.items():
        for mode, v in modes.items():
            ref = original["delays"][d]["policies"][mode]
            if v["loss_minus_gain_bounds"] != list(map(clock._exact, ref["loss_minus_gain_bounds"])) or v["outcome"] != ref["outcome"]:
                raise ArithmeticError("pooled weights fail to recover pinned delay comparisons")

    omissions = {}
    for k, g in groups.items():
        rest = weighted((v for r, v in groups.items() if r != k), reign_weight)
        own = {d: case["policies"] for d, case in g["delays"].items()}
        omissions[k] = dict(
            omitted_accessions=g["accession_reigns"],
            within_polity_margin_at_zero=own["0"][delay.MODES[0]]["loss_minus_gain_bounds"],
            omit_polity_margin_at_zero=rest["0"][delay.MODES[0]]["loss_minus_gain_bounds"],
            omit_polity_guaranteed_through=landmarks(rest),
        )
    return dict(
        polities=len(groups), accession_reigns=original["accession_reigns"],
        by_weighting={"reign": dict(delays=pooled, guaranteed_through=landmarks(pooled)),
                      "equal_polity": dict(delays=balanced, guaranteed_through=landmarks(balanced))},
        leave_one_polity_out=omissions,
    )


def report():
    delay_raw = (clock.HERE/DELAY_FILE).read_bytes()
    coverage_raw = (clock.HERE/"successor_stake_coverage_report.json").read_bytes()
    if sha256(delay_raw).hexdigest() != DELAY_SHA256 or sha256(coverage_raw).hexdigest() != clock.COVERAGE_SHA256:
        raise ValueError("pinned successor archive changed")
    original, coverage = json.loads(delay_raw), json.loads(coverage_raw)
    for name, path in (("reign_extract_sha256", clock.REIGNS/"reigns.csv"),
                       ("terminal_extract_sha256", clock.TERMINALS/"terminal_codes.csv")):
        if sha256(path.read_bytes()).hexdigest() != coverage[name]:
            raise ValueError(f"{name} changed")
    records = clock.load_extract()
    terminal = {k: kin for k, (_, kin) in clock.load_terminal().items()}
    first, tail, gain = (clock._exact(coverage[k])
                         for k in ("first_public_gap", "stationary_public_tail", "immediate_gain"))
    return dict(
        schema="institutional-lab/successor-polity-sensitivity/v1",
        scope="historical sample composition; not estimation of regime, payments or independent polities",
        baseline_delay_sha256=DELAY_SHA256, coverage_archive_sha256=clock.COVERAGE_SHA256,
        gain=gain, nominal_share=clock.SHARE, fiscal_discount=clock.DISCOUNT, fiscal_cap=clock.CAP,
        cases={name: panel(records, terminal, first, tail, gain, gap, original["cases"][name])
               for name, gap in delay.SAME_CLOCKS},
    )


if __name__ == "__main__":
    print(json.dumps(report(), default=str, sort_keys=True, indent=2))
