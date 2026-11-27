"""Test an assumed post-succession financial stake, not a measured transfer."""

import json
from fractions import Fraction as F

from empirical.regional_tax_base.levy_discipline_horizon import report as fiscal, tail_weight
from empirical.regional_tax_base.same_roll_levy_bounds import _exact
from empirical.succession.natural_ends import load as load_terminal
from empirical.succession.reign_exposure_replay import durations
from empirical.succession.ruler_records import SOURCE, load_extract


def replay(records, terminal, cap, discount, first, tail, gain):
    """Bounds for joint completion of missing durations and kinship.

    At horizon h, a coded close-family successor retains fraction rho of
    the cost after h through the modeled cap. The non-close case retains
    none. The assumed stake persists through the cap independently of
    any successor's tenure.
    """
    records = tuple(records)
    keys = {(r.polity, r.reign) for r in records}
    seen = {(r.polity, r.reign) for r in records if r.terminal_observed}
    if len(keys) != len(records) or set(terminal) != seen:
        raise ValueError("terminal codes must join one-to-one to all and only observed endings")
    if any(v not in (0, 1) for v in terminal.values()):
        raise ValueError("invalid close-family code")
    b, g, gain = map(_exact, (first, tail, gain))
    if min(b, g, gain) < 0:
        raise ValueError("gaps and gain must be nonnegative")
    low, high, _ = durations(records, cap)
    accession = [r for r in records if r.first == r.accession]
    n_reigns = len(low)
    values = [F(0)] + [b+g*tail_weight(discount, h) for h in range(1, cap+1)]
    base = [sum(values[h] for h in a)/n_reigns for a in (low, high)]
    paired_sum = remainder_sum = 0
    completed = kin_count = 0
    for row, h in zip(accession, low):
        if not row.terminal_observed:
            continue
        k = terminal[(row.polity, row.reign)]
        rem = values[cap]-values[h]
        paired_sum += k*rem
        remainder_sum += rem
        kin_count += k
        completed += 1
    slope = F(paired_sum, n_reigns)
    return {
        "n_accession_reigns": n_reigns,
        "n_observed_terminal": completed,
        "n_observed_close_family_successors": kin_count,
        "cost_without_retention": base,
        "additional_cost_per_unit_retention": slope,
        "retention_thresholds_if_positive_slope": {
            "strict_deviation_below": (gain-base[1])/slope if slope else None,
            "strict_restraint_above": (gain-base[0])/slope if slope else None,
        },
        "observed_terminal_only": {
            "paired_remaining_loss": F(paired_sum, completed) if completed else None,
            "remaining_loss_if_independent": (
                F(kin_count*remainder_sum, completed**2) if completed else None),
        },
    }


def assess(case, retention, gain):
    rho, gain = map(_exact, (retention, gain))
    if not 0 <= rho <= 1 or gain < 0:
        raise ValueError("retention must be in [0, 1] and gain nonnegative")
    lo, hi = (base+rho*case["additional_cost_per_unit_retention"]
              for base in case["cost_without_retention"])
    if gain < lo:
        outcome = "strict_restraint_for_all_completions"
    elif hi < gain:
        outcome = "strict_deviation_for_all_completions"
    elif lo == hi == gain:
        outcome = "tie_for_all_completions"
    else:
        outcome = "no_uniform_strict_decision"
    return {"cost_bounds": [lo, hi], "outcome": outcome}


def report():
    rows = load_extract()
    terminal = {key: kin for key, (_, kin) in load_terminal().items()}
    prior = fiscal()
    b, g, gain = prior["durable_first_gap"], prior["durable_stationary_tail_gap"], 1_600_000
    results = {}
    for cap, q in ((45, ".95"), (45, ".99"), (89, ".95"), (89, ".99")):
        case = replay(rows, terminal, cap, q, b, g, gain)
        case["outcomes_by_retention"] = {k: assess(case, k, gain)["outcome"]
                                         for k in ("0", "0.04", "0.07", "1")}
        results[f"{cap}_bins_at_{q}"] = case
    return {
        "scope": "Archival succession timing and kinship transported into a hypothetical payoff model.",
        "source": SOURCE,
        "first_public_gap": b,
        "stationary_public_tail": g,
        "immediate_gain": gain,
        "cases": results,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
