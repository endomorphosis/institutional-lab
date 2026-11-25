"""Exact policy comparison when misconduct can switch between two actions."""
from fractions import Fraction as F
from itertools import product

CAP = F(3, 20)
SIGNALS = ("ordinary", "visible_marker", "quiet_marker")
ACTIONS = ("compliance", "visible_deviation", "quiet_deviation")
LAWS = tuple(tuple(F(x, 20) for x in row) for row in ((16, 2, 2), (4, 14, 2), (11, 2, 7)))
GAINS = F(0), F(3), F(3, 2)
PENALTY = F(10)
Rule = tuple[F, F, F]


def charges(rule: Rule) -> tuple[F, ...]:
    if len(rule) != len(SIGNALS) or any(not 0 <= p <= 1 for p in rule):
        raise ValueError("expected three charge probabilities in [0,1]")
    return tuple(sum(p * q for p, q in zip(law, rule, strict=True)) for law in LAWS)


def margins(rule: Rule) -> tuple[F, ...]:
    cost = charges(rule)
    return tuple(gain - PENALTY * (conditional - cost[0])
                 for gain, conditional in zip(GAINS, cost, strict=True))


def candidates(cap: F) -> tuple[Rule, ...]:
    """Vertices of the two informative coordinates, split along the payoff tie."""
    if not 0 <= cap <= 1:
        raise ValueError("cap must be a probability")
    # Charging on the ordinary signal only makes both deviations more attractive,
    # and it consumes the false-charge budget. Set that charge probability to zero.
    # Lines are y=0, y=1, z=0, z=1, y+z=10 cap, and 6y-(5/2)z=3/2.
    lines = [(F(1), F(0), F(0)), (F(1), F(0), F(1)),
             (F(0), F(1), F(0)), (F(0), F(1), F(1)),
             (F(1), F(1), 10 * cap), (F(6), F(-5, 2), F(3, 2))]
    feasible = set()
    for i, (a, b, c) in enumerate(lines):
        for d, e, f in lines[i + 1:]:
            determinant = a*e - b*d
            if determinant:
                y, z = (c*e - b*f)/determinant, (a*f - c*d)/determinant
                if 0 <= y <= 1 and 0 <= z <= 1 and y + z <= 10*cap:
                    feasible.add((F(0), y, z))
    return tuple(sorted(feasible))


def select(cap: F, objective: str, deterministic: bool = False) -> Rule:
    if not 0 <= cap <= 1:
        raise ValueError("cap must be a probability")
    if objective not in ("worst_deviation", "equal_weight_mean", "visible_only"):
        raise ValueError("unknown objective")
    options = (tuple(map(F, point)) for point in product((0, 1), repeat=3)) if deterministic else candidates(cap)

    def score(rule: Rule) -> tuple[F, F, Rule]:
        _, a, b = margins(rule)
        loss = max(a, b) if objective == "worst_deviation" else (a+b)/2 if objective == "equal_weight_mean" else a
        return loss, charges(rule)[0], rule

    return min((r for r in options if charges(r)[0] <= cap), key=score)


def result(rule: Rule) -> dict:
    payoffs = margins(rule)
    return {
        "charge_rule": list(map(str, rule)),
        "charge_rates_by_action": list(map(str, charges(rule))),
        "relative_payoffs": list(map(str, payoffs)),
        "worst_deviation": str(max(payoffs[1:])),
        "best_responses": [a for a, p in zip(ACTIONS, payoffs, strict=True) if p == max(payoffs)],
    }


def report() -> dict:
    return {
        "kind": "synthetic_exact_assay",
        "signals": list(SIGNALS),
        "actions": list(ACTIONS),
        "signal_probabilities_by_action": [list(map(str, row)) for row in LAWS],
        "private_gain_by_action": list(map(str, GAINS)),
        "charge_cost": str(PENALTY),
        "false_charge_cap": str(CAP),
        "strict_deterministic_minimum_cap": "1/5",
        "randomized_weak_minimum_cap": "11/100",
        "at_15_percent": {
            "no_charges": result((F(0),) * 3),
            "only_original_deviation": result(select(CAP, "visible_only")),
            "equal_weight_mean": result(select(CAP, "equal_weight_mean")),
            "deterministic_worst_deviation": result(select(CAP, "worst_deviation", deterministic=True)),
            "randomized_worst_deviation": result(select(CAP, "worst_deviation")),
        },
        "frontier": {str(c): result(select(c, "worst_deviation"))
                     for c in (F(1, 10), F(11, 100), F(3, 25), CAP, F(1, 5))},
    }


if __name__ == "__main__":
    import json

    print(json.dumps(report(), indent=2, sort_keys=True))
