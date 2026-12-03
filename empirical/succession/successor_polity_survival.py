"""Cross frozen successor delay/survival parameters with archive composition weights."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path

from empirical.succession import successor_claim_persistence as clock
from empirical.succession import successor_collection_delay as delay
from empirical.succession import successor_delay_survival as joint
from empirical.succession.successor_stake_coverage import matched_clocks

PROBS = (".995", "1")
PINNED = {
    "coverage": ("successor_stake_coverage_report.json", clock.COVERAGE_SHA256),
    "pooled_delay_survival": ("successor_delay_survival_report.json",
                             "19eef8bf61e11d31fd3afd0ca1f5062247512cd53cff5fae2ca0cfcf68213da6"),
    "polity_delay": ("successor_polity_sensitivity_report.json",
                     "5aa13ea7b694a348b1bf1929aa1c38eff584d2a80e25cedda5c8642fe6aba1e6"),
}
SETTINGS = tuple(product(delay.DELAYS, delay.MODES, PROBS))
OUTCOMES = (
    "strict_restraint_for_all_completions", "strict_deviation_for_all_completions",
    "tie_for_all_completions", "no_uniform_strict_decision",
)
OMISSION_SETTING = (0, delay.MODES[0], ".995")


def mean_interval(weighted_intervals):
    rows = [(n, lo, hi) for n, (lo, hi) in weighted_intervals]
    if not rows or any(type(n) is not int or n < 1 or type(lo) not in (int, F)
                       or type(hi) not in (int, F) or lo > hi for n, lo, hi in rows):
        raise ValueError("expected ordered intervals with positive integer weights")
    total = sum(n for n, _, _ in rows)
    return tuple(sum((row[0] * row[i] for row in rows), F(0)) / total
                 for i in (1, 2))


def strict_mixture_cutoff(accession, equal_code):
    """Report the exact cutoff when just one endpoint weighting passes."""
    if any(type(x) not in (int, F) for x in (accession, equal_code)):
        raise ValueError("mixture margins must be exact")
    accession, equal_code = F(accession), F(equal_code)
    if (accession > 0) == (equal_code > 0):
        return None
    cutoff = -accession / (equal_code-accession)
    if not 0 <= cutoff <= 1:
        raise ArithmeticError("mixture cutoff left the unit interval")
    return {"equal_polity_weight_at_tie": cutoff,
            "strict_restraint_when_lambda": "above_cutoff" if accession <= 0 else "below_cutoff"}


def _polity(rows, terminal, first, tail, gain, gap):
    basis = matched_clocks(rows, terminal, clock.CAP, clock.DISCOUNT,
                           first, tail, gain, allow_next_year=bool(gap))
    n, split = clock.exposure_counts(rows, terminal, clock.CAP, gap)
    hist = [split[0][i] + split[1][i] for i in (0, 1)]
    start = [base-gain for base in basis["cost_without_retention"]]
    panel = {}
    for d in delay.DELAYS:
        coeff = [joint.cash_coefficients(h, d, clock.DISCOUNT, tail, n) for h in hist]
        for m, mode in enumerate(delay.MODES):
            for p in PROBS:
                ends = tuple(start[i] + clock.SHARE * clock.polynomial(coeff[i][m], F(p)) for i in (0, 1))
                if ends[0] > ends[1]:
                    raise ArithmeticError("polity mean endpoint order violated")
                panel[d, mode, p] = ends
    return n, panel, tuple(start)


def _render(ends):
    return {"loss_minus_gain_bounds": list(ends), "outcome": clock.outcome(*ends, 0)}


def _last_strict(panel):
    result = {}
    for mode, p in product(delay.MODES, PROBS):
        floors = [panel[d, mode, p][0] for d in delay.DELAYS]
        if any(new > old for old, new in zip(floors, floors[1:])):
            raise ArithmeticError("longer waiting raised the margin lower endpoint")
        result.setdefault(mode, {})[p] = max((d for d, lo in enumerate(floors) if lo > 0), default=None)
    return result


def _outcomes(intervals):
    observed = Counter(clock.outcome(*ends, 0) for ends in intervals)
    return {key: observed[key] for key in OUTCOMES}


def _span(intervals):
    lows, highs = zip(*intervals, strict=True)
    return {"lower_endpoint_min_max": [min(lows), max(lows)],
            "upper_endpoint_min_max": [min(highs), max(highs)]}


def _omission(groups, pooled, total_n):
    details, remains = {}, []
    for key, (n, local) in groups.items():
        if not 0 < n < total_n:
            raise ValueError("omission requires a nonempty retained accession panel")
        endpoints = local[OMISSION_SETTING]
        remain = tuple((total_n*a-n*b)/(total_n-n) for a, b in zip(pooled, endpoints, strict=True))
        remains.append(remain)
        details[key] = {
            "omitted_accession_reigns": n,
            "own_polity_mean_interval": _render(endpoints),
            "renormalized_accession_mean_outcome": clock.outcome(*remain, 0),
        }
    return {
        "delay": 0, "per_period_survival": ".995", "both_collection_policies_coincide": True,
        "across_omissions_endpoint_ranges": _span(remains),
        "omission_outcome_counts": _outcomes(remains),
        "omitted_polity_code": details,
    }


def _assert_reference(actual, reference, label):
    if list(actual) != list(map(F, reference["loss_minus_gain_bounds"])) or (
            clock.outcome(*actual, 0) != reference["outcome"]):
        raise ArithmeticError(f"reweighting does not reproduce pinned {label}")


def _screen(group_rows, terminal, first, tail, gain, gap, pooled_ref, polity_ref):
    groups, bases = {}, {}
    for key, rows in sorted(group_rows.items()):
        local_terminal = {(r.polity, r.reign): terminal[r.polity, r.reign] for r in rows if r.terminal_observed}
        n, panel, base = _polity(rows, local_terminal, first, tail, gain, gap)
        groups[key] = n, panel
        bases[key] = n, base
    total_n = sum(n for n, _ in groups.values())
    if total_n != 716 or len(groups) != 27 or pooled_ref["accession_reigns"] != total_n or (
            polity_ref["accession_reigns"] != total_n or polity_ref["polities"] != len(groups)):
        raise ArithmeticError("clock cohort does not reconcile to both pinned reports")
    cases, weighted, equal = {}, {}, {}
    for setting in SETTINGS:
        d, mode, p = setting
        accession = mean_interval((n, v[setting]) for n, v in groups.values())
        polity = mean_interval((1, v[setting]) for _, v in groups.values())
        local = [v[setting] for _, v in groups.values()]
        weighted[setting], equal[setting] = accession, polity
        _assert_reference(accession, pooled_ref["by_delay"][str(d)][mode]["probes"][p], "pooled delay-survival")
        if p == "1":
            for key, points in (("reign", accession), ("equal_polity", polity)):
                _assert_reference(points, polity_ref["by_weighting"][key]["delays"][str(d)][mode], "polity delay")
        cases.setdefault(str(d), {}).setdefault(mode, {})[p] = {
            "accession_weighted": _render(accession),
            "equal_polity_code_weighted": _render(polity),
            "polity_code_mean_outcome_counts": _outcomes(local),
            "accession_to_equal_polity_lower_margin_mixture_cutoff": strict_mixture_cutoff(accession[0], polity[0]),
        }

    other_no_delay = (0, delay.MODES[1], ".995")
    if any(v[OMISSION_SETTING] != v[other_no_delay] for _, v in groups.values()):
        raise ArithmeticError("zero-delay collection policies must coincide")
    base_accession = mean_interval(bases.values())
    base_polity = mean_interval((1, base) for _, base in bases.values())
    control = {
        "accession_weighted": _render(base_accession),
        "equal_polity_code_weighted": _render(base_polity),
        "polity_code_mean_outcome_counts": _outcomes([base for _, base in bases.values()]),
        "accession_to_equal_polity_lower_margin_mixture_cutoff": strict_mixture_cutoff(
            base_accession[0], base_polity[0]),
    }
    return {
        "accession_reigns": total_n,
        "polity_codes": len(groups),
        "by_delay_then_collection_policy_then_survival": cases,
        "latest_tested_strict_delay": {"accession_weighted": _last_strict(weighted),
                                      "equal_polity_code_weighted": _last_strict(equal)},
        "within_polity_code_latest_tested_strict_delay": {
            key: {"accession_reigns": n, "latest_tested_strict_delay": _last_strict(v)}
            for key, (n, v) in groups.items()
        },
        "leave_one_polity_code_out_at_zero_delay_point_995": _omission(groups, weighted[OMISSION_SETTING], total_n),
    }, control


def report():
    basis, pooled, polity = (joint.pinned(*PINNED[key]) for key in (
        "coverage", "pooled_delay_survival", "polity_delay"))
    extracts = {}
    for key, path in (("reign_extract_sha256", clock.REIGNS / "reigns.csv"),
                      ("terminal_extract_sha256", clock.TERMINALS / "terminal_codes.csv")):
        digest = sha256(path.read_bytes()).hexdigest()
        if digest != basis[key]:
            raise ValueError(f"{key} mismatch")
        extracts[key] = digest
    rows = clock.load_extract()
    terminal = {key: kin for key, (_, kin) in clock.load_terminal().items()}
    first, tail, gain = map(clock._exact, (basis["first_public_gap"], basis["stationary_public_tail"],
                                           basis["immediate_gain"]))
    groups = defaultdict(list)
    for r in rows:
        groups[r.polity].append(r)
    cases, controls = {}, []
    for name, gap in delay.SAME_CLOCKS:
        case, control = _screen(groups, terminal, first, tail, gain, gap,
                                pooled["cases"][name], polity["cases"][name])
        cases[name] = case
        controls.append(control)
    if controls[0] != controls[1]:
        raise ArithmeticError("zero-successor-cash control must be invariant to the link screen")
    return {
        "schema": "institutional-lab/successor-polity-survival-sensitivity/v1",
        "source_report_pins": {k: {"file": v[0], "sha256": v[1]} for k, v in PINNED.items()},
        "source_extract_pins": extracts,
        "report_clock_parameters": {
            "accession_reigns": sum(r.first == r.accession for r in rows), "roster_records": len(rows),
            "polity_codes": len(groups), "fiscal_cap": clock.CAP, "discount": clock.DISCOUNT,
            "retained_share": clock.SHARE, "immediate_gain": gain,
            "first_public_gap": first, "stationary_public_tail": tail,
            "per_period_survival_probes": PROBS, "tested_delays": delay.DELAYS,
        },
        "cases": cases,
        "zero_successor_cash_control_both_screens": controls[0],
        "scope": [
            "Same frozen accession clocks and completion conventions. Collection, successor-claim survival, "
            "fiscal discounting, and private gain are scenario inputs; no measured payments or enforcement.",
            "Accession-weighted means give each included accession the same weight; equal-polity weights "
            "give each archived code's mean the same weight. These are separate archive summaries, not "
            "estimated populations or a policy mixture.",
            "Strict restraint means the lower endpoint of a displayed mean exceeds zero. A positive pooled "
            "mean does not establish positive margins for every polity mean or for every accession or ruler. "
            "Strict-pass counts count polity codes, not laws, rulers, independent clusters, or outcome prevalence.",
            "The reported mixture cutoff concerns only an interpolation of the two weighting conventions' "
            "lower margins; equality is not strict. No calibrated or estimated mixture is implied. The zero-successor-cash "
            "control holds every in-office fiscal assumption fixed and turns off only the successor increment.",
            "The leave-one-code-out check removes all of one code's accessions and resamples none. "
            "Its ranges summarize deterministic composition sensitivity at delay 0, survival .995 only. "
            "A landmark at 8 means through the last tested delay, not beyond it.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="write a new file instead of stdout")
    args = parser.parse_args()
    if args.output is not None and os.path.lexists(args.output):
        parser.error("refusing to overwrite an existing file")
    text = json.dumps(report(), indent=2, sort_keys=True, default=str) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(text)


if __name__ == "__main__":
    main()
