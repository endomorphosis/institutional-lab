"""A pre-state policy fixture with fixed portfolio and receipt marginals."""

from fractions import Fraction as F
from itertools import product
import json

from institutional_lab.policy_mixed_equilibria import PROFILES, solve_two_policy_game
from institutional_lab.portfolio_policy_competition import compute
from validation.bilateral_policy_competition.run_checks import residents

STAKES = (F(0), F(1, 4))
VALUES = (1, 7)
OVERLAPS = (F(0), F(1, 8), F(1, 4), F(3, 8), F(1, 2))


def world(value, stake):
    return compute(residents(value), admission_slots=(1, 1), extraction_gains=(3, 3),
                   local_shares=(F(1, 2),) * 2, rival_shares=(stake,) * 2)


def state_law(overlap):
    """Low-low, low-high, high-low and high-high on fixed balanced marginals."""
    if type(overlap) is not F or not 0 <= overlap <= F(1, 2):
        raise ValueError("High-high overlap must be an exact probability in [0, 1/2]")
    return (overlap, F(1, 2) - overlap, F(1, 2) - overlap, overlap)


def case(worlds, overlap):
    weights = state_law(overlap)
    payoffs = {p: tuple(sum((w * F(r["outcomes"][p]["controller_payoffs"][i])
                            for w, r in zip(weights, worlds)), F(0)) for i in (0, 1)) for p in PROFILES}
    game = solve_two_policy_game(payoffs)
    return {
        "state_probabilities": list(map(str, weights)),
        "expected_controller_payoffs": {p: list(map(str, v)) for p, v in payoffs.items()},
        "unilateral_extraction_margins": game["deviation_endpoints"],
        "pure_equilibria": game["pure_nash_profiles"],
        "all_independent_equilibrium_probability_cells": game["equilibrium_cells"],
    }


def report():
    inputs = tuple(product(STAKES, VALUES))
    worlds = [world(value, stake) for stake, value in inputs]
    state_results = []
    fixed_mobility = {
        p: worlds[0]["outcomes"][p]["final_jurisdiction"] for p in PROFILES
    }
    for (stake, value), r in zip(inputs, worlds):
        outcomes = r["outcomes"]
        if any(outcomes[p]["final_jurisdiction"] != fixed_mobility[p] for p in PROFILES):
            raise ArithmeticError("Conditional movement changed across receipt/stake states")
        state_results.append({
            "rival_share": str(stake), "receiving_value": value,
            "input_sha256": r["input_sha256"],
            "passive_shares": r["passive_shares"],
            "enterprise_receipts": {p: outcomes[p]["enterprise_receipts"] for p in PROFILES},
            "controller_payoffs": {p: outcomes[p]["controller_payoffs"] for p in PROFILES},
        })
    mean_world = world(4, F(1, 8))
    return {
        "schema": "institutional-lab/portfolio-receipt-coupling/v1",
        "scope": "synthetic exact ex-ante game; no empirical fit or society run",
        "timing": "owners choose simultaneously knowing the law before the common state is revealed",
        "mean_rival_share": "1/8",
        "mean_receiving_value": 4,
        "state_order": state_results,
        "fixed_mobility_by_policy": fixed_mobility,
        "cases_by_high_high_probability": {str(q): case(worlds, q) for q in OVERLAPS},
        "mean_inputs_comparator": {
            "expected_controller_payoffs": {
                p: mean_world["outcomes"][p]["controller_payoffs"] for p in PROFILES
            },
            "unilateral_extraction_margins": mean_world["nash_set"]["deviation_endpoints"],
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
