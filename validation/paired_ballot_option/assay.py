"""Exact paired recall outcomes when the same provisional roster counts in both arms."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from math import comb

# Four response types, indexed by the same voter's (compliance, diversion) votes.
TYPES = ((0, 0), (0, 1), (1, 0), (1, 1))


def local_roster_weights(types, counted):
    """Number of subsets with a given pair of provisional removal-vote totals."""
    if (len(types) != len(TYPES) or any(type(n) is not int or n < 0 for n in types)
            or type(counted) is not int or not 0 <= counted <= sum(types)):
        raise ValueError("invalid types or counted roster")
    n00, n01, n10, n11 = types
    out = Counter()
    for k01, k10, k11 in product(*(range(min(n, counted) + 1) for n in (n01, n10, n11))):
        k00 = counted - k01 - k10 - k11
        if 0 <= k00 <= n00:
            w = comb(n00, k00) * comb(n01, k01) * comb(n10, k10) * comb(n11, k11)
            out[k10 + k11, k01 + k11] += w
    if sum(out.values()) != comb(sum(types), counted):
        raise ArithmeticError("did not count all adjudicated rosters")
    return out


def evaluate(strata, ordinary_remove, ordinary_retain, quorum, gain, loss):
    """Risk-neutral incumbent, either blind or informed about the accepted roster.

    Nominal votes for each action are stipulated; eligibility draws are shared
    across the two counterfactuals and uniform within each disjoint stratum.
    """
    if any(type(x) is not int or x < 0 for x in
           (ordinary_remove, ordinary_retain, quorum, gain, loss)):
        raise ValueError("require nonnegative integer ballot and payoff inputs")
    n_counted = ordinary_remove + ordinary_retain
    weights = Counter({(0, 0): 1})
    submissions = [ordinary_remove, ordinary_remove]
    for types, slots in strata:
        layer = local_roster_weights(types, slots)
        n_counted += slots
        submissions[0] += types[2] + types[3]
        submissions[1] += types[1] + types[3]
        combined = Counter()
        for ((c, d), n), ((p, q), w) in product(weights.items(), layer.items()):
            combined[c+p, d+q] += n*w
        weights = combined

    def removed(provisional_remove):
        return int(n_counted >= quorum and 2 * (ordinary_remove + provisional_remove) > n_counted)

    removals = Counter(dict.fromkeys(TYPES, 0))
    for (c, d), weight in weights.items():
        removals[removed(c), removed(d)] += weight
    total = sum(removals.values())
    prob = {path: F(w, total) for path, w in removals.items()}
    margins = [sum((p for path, p in prob.items() if path[i]), F(0)) for i in (0, 1)]
    net = {path: gain - loss*(path[1]-path[0]) for path in TYPES}
    always = sum(prob[path]*net[path] for path in TYPES)
    informed = sum(prob[path]*max(0, net[path]) for path in TYPES)
    return dict(
        counted=n_counted,
        submitted_remove_by_action=submissions,
        rosters=total,
        removal_probability_by_action=margins,
        joint_removal_probability={f"{c}{d}": prob[c, d] for c, d in TYPES},
        always_divert_advantage=always,
        best_blind_advantage=max(0, always),
        roster_informed_advantage=informed,
        value_of_roster_information=informed-max(0, always),
        roster_informed_strict_diversion_probability=sum((prob[path] for path in TYPES if net[path] > 0), F(0)),
        roster_informed_indifference_probability=sum((prob[path] for path in TYPES if net[path] == 0), F(0)),
    )


def build():
    # Identical submitted votes, local sizes, admission slots, quorum, g and L.
    # Only whether the same people support removal under both actions changes.
    return dict(
        schema="institutional-lab/paired-ballot-option/v1",
        scope="Synthetic paired rosters and stipulated votes, no fit to elections or officeholders.",
        fixtures={
            label: evaluate(((types, 5), (types, 5)), 8, 8, 25, 1, 3)
            for label, types in (("persistent", (5, 0, 0, 5)),
                                 ("mixed", (3, 2, 2, 3)),
                                 ("switching", (0, 5, 5, 0)))
        },
    )


if __name__ == "__main__":
    print(json.dumps(build(), default=str, indent=2, sort_keys=True))
