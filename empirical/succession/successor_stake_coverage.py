"""A matched historical-clock sensitivity for non-dynastic continuity."""
from fractions import Fraction as F
from hashlib import sha256
import json

from empirical.regional_tax_base.levy_discipline_horizon import report as fiscal
from empirical.regional_tax_base.same_roll_levy_bounds import _exact
from empirical.succession.natural_ends import ROOT as TERMINALS, load as load_terminal
from empirical.succession.ruler_records import ROOT as REIGNS, SOURCE, load_extract
from empirical.succession.successor_clock import clock

SHARES = ("0", ".07", ".09", ".12", "1")
SETTINGS = ((45, ".99", True), (45, ".99", False), (89, ".99", True), (45, ".95", True))


def matched_clocks(records, terminal, cap, discount, first, tail, gain, *, allow_next_year=False):
    """Use the same cohort and screen; only the permitted stake varies by code."""
    records = tuple(records)
    if any(type(k) is not int or k not in (0, 1) for k in terminal.values()):
        raise ValueError("expected binary close-family terminal codes")
    policies = {"close_family": terminal,
                "other_code": {key: 1-k for key, k in terminal.items()},
                "all_observed_codes": dict.fromkeys(terminal, 1)}
    cases = {name: clock(records, mask, cap, discount, first, tail, gain,
                         allow_next_year=allow_next_year) for name, mask in policies.items()}
    baseline = cases["close_family"]["cost_without_retention"]
    slopes = {name: case["additional_cost_per_unit_retention_bounds"]
              for name, case in cases.items()}
    if (any(c["cost_without_retention"] != baseline for c in cases.values())
            or [a+b for a, b in zip(slopes["close_family"], slopes["other_code"])]
            != slopes["all_observed_codes"]
            or any(cases["close_family"]["counts"][k]+cases["other_code"]["counts"][k]
                   != v for k, v in cases["all_observed_codes"]["counts"].items())):
        raise ArithmeticError("terminal-code split does not reconcile on common clock")
    return {
        "cost_without_retention": baseline,
        "additional_cost_per_unit_share": slopes,
        "clock_counts": {n: c["counts"] for n, c in cases.items()},
        "common_share_break_even": {n: c["break_even_retention"] for n, c in cases.items()},
    }


def decisions(case, family_share, other_share, gain):
    family_share, other_share, gain = map(_exact, (family_share, other_share, gain))
    if not (0 <= family_share <= 1 and 0 <= other_share <= 1 and gain >= 0):
        raise ValueError("shares must be in [0,1] and gain nonnegative")
    slopes = case["additional_cost_per_unit_share"]
    lo, hi = (base+family_share*family+other_share*other for base, family, other in
              zip(case["cost_without_retention"], slopes["close_family"], slopes["other_code"]))
    outcome = "no_uniform_strict_decision"
    if lo > gain:
        outcome = "strict_restraint_for_all_completions"
    elif hi < gain:
        outcome = "strict_deviation_for_all_completions"
    elif lo == hi == gain:
        outcome = "tie_for_all_completions"
    # Same-completion gain from adding coverage of code 0, not a difference
    # of independently completed aggregate cost intervals.
    return {"cost_bounds": [lo, hi], "outcome": outcome,
            "paired_increment_at_fixed_family_share": [other_share*v for v in slopes["other_code"]]}


def report():
    rows = load_extract()
    terminal = {key: kin for key, (_, kin) in load_terminal().items()}
    prior = fiscal()
    first, tail = prior["durable_first_gap"], prior["durable_stationary_tail_gap"]
    gain = 1_600_000
    cases = {}
    for cap, discount, allow in SETTINGS:
        frame = f"{cap}_bins_at_{discount}_" + ("same_or_next_year" if allow else "same_year")
        case = matched_clocks(rows, terminal, cap, discount, first, tail, gain, allow_next_year=allow)
        case["equal_magnitude_scenarios"] = {
            share: {name: decisions(case, f, o, gain) for name, f, o in
                    (("family_only", share, "0"), ("other_only", "0", share),
                     ("all_observed_codes", share, share))}
            for share in SHARES}
        cases[frame] = case
    accession = [r for r in rows if r.first == r.accession]
    keys = [(r.polity, r.reign) for r in accession if r.terminal_observed]
    return {
        "schema": "institutional-lab/successor-stake-coverage/v1",
        "scope": "Archival clocks with hypothetical coverage; code zero is not verified non-kin succession.",
        "source": SOURCE,
        "reign_extract_sha256": sha256((REIGNS/"reigns.csv").read_bytes()).hexdigest(),
        "terminal_extract_sha256": sha256((TERMINALS/"terminal_codes.csv").read_bytes()).hexdigest(),
        "cohort": {"accession_reigns": len(accession), "observed_terminal": len(keys),
                   "close_family_code": sum(terminal[key] for key in keys)},
        "first_public_gap": first, "stationary_public_tail": tail, "immediate_gain": gain,
        "cases": cases,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
