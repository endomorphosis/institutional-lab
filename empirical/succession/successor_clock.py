"""Restrict the hypothetical retained stake to one successor's tenure."""

import json
from collections import Counter
from fractions import Fraction as F

from empirical.regional_tax_base.levy_discipline_horizon import report as fiscal, tail_weight
from empirical.regional_tax_base.same_roll_levy_bounds import _exact
from empirical.succession.natural_ends import load as load_terminal
from empirical.succession.ruler_records import SOURCE, load_extract
from empirical.succession.succession_stake_replay import replay as through_cap


def clock(records, terminal, cap, discount, first, tail, gain, *, allow_next_year=False):
    """Bound discounted stake increments under a conservative adjacent-row screen.

    Missing links may have zero to full remainder. A linked censored
    successor provides a minimum, but its later end is unknown.
    """
    rows = tuple(records)
    prior = through_cap(rows, terminal, cap, discount, first, tail, gain)
    lookup = {(r.polity, r.reign): r for r in rows}
    accession = [r for r in rows if r.first == r.accession]
    counts = Counter({k: 0 for k in ("eligible", "same_year", "next_year",
                                    "linked_terminal_observed", "unlinked")})
    tail_values = [F(0)] + [tail_weight(discount, h) for h in range(1, cap+1)]
    moments = [F(0), F(0)]
    for r in accession:
        h = min(cap, r.last-r.accession+1)
        if h == cap or not terminal.get((r.polity, r.reign), 0):
            continue
        counts["eligible"] += 1
        after = lookup.get((r.polity, r.reign+1))
        gap = after.accession-r.last if after else None
        if after is None or after.first != after.accession or gap not in (
                (0, 1) if allow_next_year else (0,)):
            counts["unlinked"] += 1
            later = (h, cap)
        else:
            counts["same_year" if gap == 0 else "next_year"] += 1
            counts["linked_terminal_observed"] += int(after.terminal_observed)
            seen_to = min(cap, h+after.last-r.last)
            later = (seen_to, seen_to if after.terminal_observed else cap)
        for i, end in enumerate(later):
            moments[i] += tail_values[end]-tail_values[h]
    slopes = [_exact(tail)*x/len(accession) for x in moments]
    base = prior["cost_without_retention"]
    return {
        "counts": dict(counts),
        "cost_without_retention": base,
        "additional_cost_per_unit_retention_bounds": slopes,
        "full_remainder_slope_for_comparison": prior["additional_cost_per_unit_retention"],
        "break_even_retention": {
            "strict_deviation_below_if_upper_slope_positive":
                (_exact(gain)-base[1])/slopes[1] if slopes[1] else None,
            "strict_restraint_above_if_lower_slope_positive":
                (_exact(gain)-base[0])/slopes[0] if slopes[0] else None,
        },
    }


def payoff(case, share, gain):
    share, gain = map(_exact, (share, gain))
    if not 0 <= share <= 1 or gain < 0:
        raise ValueError("invalid share or gain")
    lo, hi = (b+share*s for b, s in zip(case["cost_without_retention"],
                                      case["additional_cost_per_unit_retention_bounds"]))
    outcome = "no_uniform_strict_decision"
    if lo > gain:
        outcome = "strict_restraint_for_all_completions"
    elif hi < gain:
        outcome = "strict_deviation_for_all_completions"
    elif lo == hi == gain:
        outcome = "tie_for_all_completions"
    return {"cost_bounds": [lo, hi], "outcome": outcome}


def report():
    rows = load_extract()
    terminal = {key: kin for key, (_, kin) in load_terminal().items()}
    prior = fiscal()
    b, g = prior["durable_first_gap"], prior["durable_stationary_tail_gap"]
    gain = 1_600_000
    cases = {}
    for cap, discount, allow in ((45, ".99", True), (45, ".99", False),
                                 (89, ".99", True), (45, ".95", True)):
        case = clock(rows, terminal, cap, discount, b, g, gain, allow_next_year=allow)
        case["outcomes"] = {r: payoff(case, r, gain)["outcome"] for r in ("0", ".07", ".12", "1")}
        cases[f"{cap}_bins_at_{discount}_" + ("same_or_next_year" if allow else "same_year")] = case
    return {
        "source": SOURCE,
        "scope": "Adjacent archival reigns proxy the duration of an assumed retained financial stake.",
        "first_public_gap": b,
        "stationary_public_tail": g,
        "immediate_gain": gain,
        "cases": cases,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
