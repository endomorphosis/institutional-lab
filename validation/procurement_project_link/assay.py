"""Exact expectations for a two-award procurement observability assay."""

import json
from fractions import Fraction as F


def ledger(awards):
    """Public prices, in order, with trusted project IDs withheld."""
    return tuple(amount for _, amount in awards)


def compliance(cap, awards):
    projects = {}
    for project, amount in awards:
        if amount <= 0:
            raise ValueError("Award amounts must be positive")
        projects[project] = projects.get(project, 0) + amount
    return {
        "line_eligible": all(amount <= cap for amount in ledger(awards)),
        "project_eligible": all(amount <= cap for amount in projects.values()),
        "project_totals": list(projects.values()),
    }


def compare(gain, penalty, q, t, f):
    """q is common sampling; t/f are conditional true/false flag probabilities."""
    gain, penalty, q, t, f = map(F, (gain, penalty, q, t, f))
    if gain <= 0 or penalty <= 0 or not all(0 <= p <= 1 for p in (q, t, f)):
        raise ValueError("Expected positive gain/penalty and probabilities between 0 and 1")
    honest_charge, split_charge = q * f, q * t
    honest, split = -penalty * honest_charge, gain - penalty * split_charge
    return {
        "parameters": {"coverage": str(q), "conditional_true_flag": str(t),
                       "conditional_false_flag": str(f)},
        "unconditional_honest_charge": str(honest_charge),
        "unconditional_split_charge": str(split_charge),
        "honest_payoff": str(honest),
        "split_payoff": str(split),
        "split_advantage": str(split - honest),
        "response": "split" if split > honest else "tie" if split == honest else "honest",
    }


def feasible_coverage(gain, penalty, t, f, false_budget):
    """Closed weak interval; strict only differs at the lower bound."""
    gain, penalty, t, f, false_budget = map(F, (gain, penalty, t, f, false_budget))
    compare(gain, penalty, 0, t, f)  # validates shared domain
    if not 0 <= false_budget <= 1:
        raise ValueError("Expected a false charge budget between 0 and 1")
    upper = min(F(1), false_budget / f) if f else F(1)
    lower = gain / (penalty * (t - f)) if t > f else None
    return {
        "min_weak_coverage": str(lower) if lower is not None else None,
        "max_coverage_under_false_budget": str(upper),
        "weak_feasible": lower is not None and lower <= upper,
        "strict_feasible": lower is not None and lower < upper,
    }


def report():
    distinct = ((0, 90), (1, 60))
    split = ((0, 90), (0, 60))
    gain, penalty, budget = 3, 10, F(1, 20)
    return {
        "scope": "synthetic two-award comparison; no estimated causal rate",
        "cap": 90,
        "public_ledger_both_worlds": ledger(distinct),
        "distinct_projects": compliance(90, distinct),
        "fragmented_project": compliance(90, split),
        "gain": gain,
        "penalty": penalty,
        "false_charge_budget": str(budget),
        "policies": {
            "public_ledger_only": compare(gain, penalty, "1/2", "3/10", "3/10"),
            "project_link_tie": compare(gain, penalty, "3/7", "4/5", "1/10"),
            "project_link_deters": compare(gain, penalty, "1/2", "4/5", "1/10"),
            "same_detection_noisier_link": compare(gain, penalty, "1/2", "4/5", "3/10"),
        },
        "coverage_budget": {
            "project_link": feasible_coverage(gain, penalty, "4/5", "1/10", budget),
            "noisier_link": feasible_coverage(gain, penalty, "4/5", "3/10", budget),
            "public_ledger_only": feasible_coverage(gain, penalty, "3/10", "3/10", budget),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
