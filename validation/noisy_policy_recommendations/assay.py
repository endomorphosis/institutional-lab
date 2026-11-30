"""Replay exact synthetic fixtures, changing only information about recommendations."""
from fractions import Fraction as F
import json

from institutional_lab.noisy_policy_recommendations import solve_noisy_policy_recommendations
from institutional_lab.policy_correlated_equilibria import PROFILES
from institutional_lab.portfolio_policy_competition import compute
from validation.bilateral_policy_competition.run_checks import residents


def _report(payoffs, accuracy, utilities=None):
    result = solve_noisy_policy_recommendations(payoffs, hint_accuracy=accuracy)
    points = [{p: F(w) for p, w in row["profile_probabilities"].items()}
              for row in result["vertices"]]
    result["profile_probability_ranges"] = ({p: [str(min(w[p] for w in points)),
                                                 str(max(w[p] for w in points))]
                                               for p in PROFILES} if points else None)
    if utilities is not None:
        ranges = {}
        for name in sorted(utilities["RR"]):
            values = [sum(w[p] * F(utilities[p][name]) for p in PROFILES) for w in points]
            ranges[name] = [str(min(values)), str(max(values))] if values else None
        result["resident_expected_net_utility_ranges"] = ranges
    return result


def build():
    panels = {}
    symmetric = [(q, q) for q in (F(1, 2), F(3, 4), F(9, 10), F(99, 100), F(1))]
    for label, value, extraction, stake in (
        ("costly_arrivals", -4, 5, F(1, 4)),
        ("valuable_arrivals", 4, 3, F(1, 4)),
    ):
        continuation = compute(residents(value), admission_slots=(1, 1),
                               extraction_gains=(extraction, extraction),
                               local_shares=(F(1, 2), F(1, 2)), rival_shares=(stake, stake))
        payoffs = {p: tuple(F(x) for x in row["controller_payoffs"])
                   for p, row in continuation["outcomes"].items()}
        utilities = {p: row["resident_net_utilities"]
                     for p, row in continuation["outcomes"].items()}
        cases = [*symmetric, (F(3, 4), F(1, 2)), (F(1, 2), F(3, 4)), (F(1), F(1, 2)), (F(1, 2), F(1))]
        panels[label] = dict(continuation_input_sha256=continuation["input_sha256"],
                             cases=[_report(payoffs, q, utilities) for q in cases])
    # No pure equilibrium: complete observation cannot sustain literal obedience.
    pennies = {"RR": (1, -1), "RX": (-1, 1), "XR": (-1, 1), "XX": (1, -1)}
    panels["abstract_matching_pennies"] = dict(cases=[
        _report(pennies, q) for q in (symmetric[0], (F(51, 100), F(1, 2)), *symmetric[1:])])
    return dict(schema="institutional-lab/noisy-policy-recommendation-examples/v1",
                panels=panels, role="synthetic fixture replay; no information channel fitted")


if __name__ == "__main__":
    print(json.dumps(build(), indent=2, sort_keys=True))
