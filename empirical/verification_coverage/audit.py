"""Replay verification selection on a fixed table of recorded outcomes."""

import json
from fractions import Fraction as F
from math import prod

from empirical.paired_reader_overlap.audit import audit as source_audit


def coverage(zero, one, both):
    """Compare full recording with retaining outcomes only for flagged cases."""
    if any(type(x) is not int or x < 0 for x in (zero, one, both)):
        raise ValueError("outcome counts must be nonnegative integers")
    all_outcomes, flagged = zero + one + both, one + both

    def rate(n, d):
        return F(n, d) if d else None

    return {
        "recorded_outcomes_0_1_2_initial_flags": [zero, one, both],
        "full_recording_any_flag_share": rate(flagged, all_outcomes),
        "full_recording_both_flag_share": rate(both, all_outcomes),
        "flagged_only_any_flag_share": rate(flagged, flagged),
        "flagged_only_both_flag_share": rate(both, flagged),
        "outcomes_not_recorded_in_flagged_only_replay": zero,
    }


def hit_probability(population, marked, draws):
    """Uniform sampling without replacement from a fixed finite roster."""
    if any(type(x) is not int for x in (population, marked, draws)) or not (
        0 <= marked <= population and 0 <= draws <= population
    ):
        raise ValueError("require integer marked and draws in [0, population]")
    if draws == 0 or marked == 0:
        return F(0)
    if draws > population - marked:
        return F(1)
    unmarked = population - marked
    numer = prod(range(unmarked-draws+1, unmarked+1))
    denom = prod(range(population-draws+1, population+1))
    return 1 - F(numer, denom)


def first_at_least(population, marked, target):
    """Return the least fixed draw count reaching target, or None if impossible."""
    hit_probability(population, marked, 0)  # Validate roster before searching.
    if type(target) not in (int, F) or not 0 <= target <= 1:
        raise ValueError("target must be an exact probability")
    if target == 0:
        return 0
    if marked == 0:
        return None
    low, high = 0, 1
    while hit_probability(population, marked, high) < target:
        low, high = high, min(population, 2*high)
    while high - low > 1:
        mid = (low + high) // 2
        if hit_probability(population, marked, mid) < target:
            low = mid
        else:
            high = mid
    return high


def _decimal_below(x, digits=8):
    """Stable bounded-size display; certificate decisions use unrounded fractions."""
    scale = 10**digits
    whole, decimal = divmod(x.numerator * scale // x.denominator, scale)
    return f"{whole}.{decimal:0{digits}d}"


def audit():
    source = source_audit()
    all_outcomes = source["index_screen_or_interval_diagnosis"]["initial_flags_0_1_2"]
    n = source["all_index_cases"]["initial_flags_0_1_2"][0]
    marked = source["interval_diagnosis_only"]["initial_flags_0_1_2"][0]
    target = F(19, 20)
    boundary = first_at_least(n, marked, target)
    points = []
    for draws in (100, 500, boundary-1, boundary):
        hit = hit_probability(n, marked, draws)
        points.append({"draws": draws, "hit_probability_floor_8_decimals": _decimal_below(hit),
                       "meets_target_exactly_or_exceeds_it": hit >= target})
    return {
        "scope": "Fixed recorded outcomes and hypothetical verification; no clinical or governance effect estimated.",
        "fixed_outcome_replay": coverage(*all_outcomes),
        "hypothetical_uniform_sample": {
            "unflagged_population": n,
            "marked_with_recorded_interval_diagnosis": marked,
            "at_least_one_hit_probability_target": target,
            "least_fixed_sample_reaching_target": boundary,
            "checkpoints": points,
        },
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2, sort_keys=True, default=str))
