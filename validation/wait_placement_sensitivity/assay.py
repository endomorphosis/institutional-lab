"""Combine eventual placement with conditional wait bounds in one stylized contrast."""
from fractions import Fraction as F
import json

from validation.wait_deadline_bounds.assay import report as wait_report


def classify(p, lo, hi, cutoff):
    """Classify strict crossing by p*q over the sharp interval q in (lo, hi]."""
    p, lo, hi, cutoff = map(F, (p, lo, hi, cutoff))
    if not (0 <= p <= 1 and 0 <= lo < hi <= 1 and 0 < cutoff <= 1):
        raise ValueError("expected probability inputs, a nonempty (lo, hi], and positive cutoff")
    lower, upper = p * lo, p * hi
    return {
        "eventual_placement_probability": p,
        "timely_probability_infimum": lower,
        "timely_probability_infimum_attained": p == 0,
        "timely_probability_attained_maximum": upper,
        "strict_deterrence_possible": upper > cutoff,
        "strict_deterrence_guaranteed": p > 0 and lower >= cutoff,
    }


def scenario(row, cutoff):
    lo = row["strict_infimum_cdf"]
    hi = row["attained_maximum_cdf"]
    possibility_threshold = cutoff / hi
    examples = {F(1)}
    if possibility_threshold <= 1:
        examples.add(possibility_threshold)
    if row["assumed_max_wait_years"] == 5:
        examples.update((F(19, 20), F(24, 25)))
    rows = []
    low = row["near_infimum_witnesses"][-1]
    high = row["maximum_witness"]
    for p in sorted(examples):
        case = classify(p, lo, hi, cutoff)
        if case["strict_deterrence_possible"] and not case["strict_deterrence_guaranteed"]:
            assert p * low["cdf_at_deadline"] <= cutoff < p * high["cdf_at_deadline"]
        rows.append(case)
    return {
        "assumed_max_wait_years": row["assumed_max_wait_years"],
        "conditional_timely_infimum_open": lo,
        "conditional_timely_maximum_attained": hi,
        "eventual_probability_must_exceed_for_possibility": possibility_threshold,
        "eventual_probability_floor_for_guarantee": cutoff / lo if lo > 0 else None,
        "any_feasible_eventual_probability_allows_deterrence": hi > cutoff,
        "any_feasible_eventual_probability_guarantees_deterrence": lo >= cutoff,
        "paired_conditional_laws_for_all_mixed_probes": {
            "no_strict_deterrence": low, "strict_deterrence": high,
        } if any(c["strict_deterrence_possible"] and not c["strict_deterrence_guaranteed"]
                 for c in rows) else None,
        "probe_probabilities": rows,
    }


def report():
    parent = wait_report()
    cutoff = parent["mechanism_strict_timely_probability_cutoff"]
    return {
        "scope": "hypothetical common p and q under both ruler actions and for each move",
        "likelihood": "P(timely placement) = P(eventual placement) * P(timely | eventual)",
        "timely_probability_strict_cutoff": cutoff,
        "conditional_moments": {
            key: parent[key] for key in ("mean_years", "second_moment_years_squared", "deadline_years")
        },
        "scenarios": [scenario(row, cutoff) for row in parent["scenarios"]],
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
