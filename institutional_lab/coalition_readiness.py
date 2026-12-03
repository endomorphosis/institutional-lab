"""Exact synthetic readiness dependence replay through existing coalition continuations."""

import argparse
from fractions import Fraction
from itertools import product
import json
from pathlib import Path

from .coalition_enforcement_game import (
    CoalitionEnforcementGame, SecurityActor, continuation_nash, terminal_outcome,
)


MASKS = tuple("".join(bits) for bits in product("01", repeat=3))
REFUSE = ("stand_down",) * 3
GAIN, OFFICE_LOSS = 3, 4
MARGINAL = Fraction(2, 3)


def mask_game(mask):
    """1 means available AND personally funded; 0 grants neither in this assay."""
    if mask not in MASKS:
        raise ValueError("readiness mask must be a three-bit string")
    return CoalitionEnforcementGame(
        actors=tuple(SecurityActor(actor_id=i, available=bit == "1", budget=int(bit),
                                   force=1, operation_cost=1,
                                   lawful_value_after_comply=0, lawful_value_after_harm=4,
                                   capture_value_after_comply=-5, capture_value_after_harm=-5)
                     for i, bit in enumerate(mask)),
        ruler_force=1, capture_candidate=0, harm_gain=GAIN, office_value=OFFICE_LOSS,
    )


def _continuation(mask):
    game = mask_game(mask)
    comply = continuation_nash(game, "comply")
    harm = continuation_nash(game, "harm")
    if REFUSE not in comply or REFUSE not in harm:
        raise ValueError(f"{mask}: all-refusal is not a pure continuation equilibrium at both histories")
    lawful = tuple(actions for actions in harm if terminal_outcome(game, "harm", actions).controller == "lawful")
    if bool(lawful) != (mask.count("1") >= 2):
        raise ValueError(f"{mask}: solver disagrees with the fixture's two-ready condition")
    coordinated = min(lawful, key=lambda actions: tuple(
        i for i, action in enumerate(actions) if action == "support_order"
    )) if lawful else REFUSE
    outcomes = {
        "comply_refusal": terminal_outcome(game, "comply", REFUSE),
        "harm_refusal": terminal_outcome(game, "harm", REFUSE),
        "harm_coordinated": terminal_outcome(game, "harm", coordinated),
    }
    return {
        "ready_count": mask.count("1"),
        "pure_ne": {"comply": [list(p) for p in comply], "harm": [list(p) for p in harm]},
        "lawful_harm_ne_count": len(lawful),
        "all_refusal_pure_ne_both_histories": True,
        "coordinated_harm_actions": list(coordinated),
        "controllers": {label: outcome.controller for label, outcome in outcomes.items()},
        "ruler_payoffs": {label: str(outcome.ruler_payoff) for label, outcome in outcomes.items()},
        "coordinated_harm_operation_spent": str(outcomes["harm_coordinated"].total_operation_spent),
    }


def _mass(value):
    if type(value) not in (int, str, Fraction):
        raise ValueError("probability must be an exact rational")
    try:
        mass = Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise ValueError("invalid rational probability") from exc
    if not 0 <= mass <= 1:
        raise ValueError("probability outside [0,1]")
    return mass


def normalize_pmf(pmf):
    """Validate exact masses keyed by readiness masks; absent masks have zero mass."""
    if type(pmf) is not dict or not set(pmf).issubset(MASKS):
        raise ValueError("PMF must map valid three-bit masks")
    masses = {mask: _mass(pmf.get(mask, 0)) for mask in MASKS}
    if sum(masses.values()) != 1:
        raise ValueError("probability masses must sum exactly to one")
    return masses


def _decision(gap):
    return "divert" if gap > 0 else "restrain" if gap < 0 else "tie"


def _evaluate_pmf(pmf, continuations):
    masses = normalize_pmf(pmf)
    marginal = tuple(sum((mass for mask, mass in masses.items() if mask[i] == "1"), Fraction(0))
                     for i in range(3))
    lawful = sum((masses[mask] for mask, row in continuations.items() if row["lawful_harm_ne_count"]), Fraction(0))
    receipts = {
        label: sum((masses[mask] * Fraction(row["ruler_payoffs"][label])
                    for mask, row in continuations.items()), Fraction(0))
        for label in ("comply_refusal", "harm_refusal", "harm_coordinated")
    }
    refuse_gap = receipts["harm_refusal"] - receipts["comply_refusal"]
    coord_gap = receipts["harm_coordinated"] - receipts["comply_refusal"]
    if coord_gap != GAIN - OFFICE_LOSS * lawful or refuse_gap != GAIN:
        raise ValueError("ruler expected gaps do not reconcile to existing payoff engine")
    return {
        "pmf_by_mask": {mask: str(mass) for mask, mass in masses.items()},
        "ready_marginals": [str(p) for p in marginal],
        "probability_lawful_harm_equilibrium_exists": str(lawful),
        "coordinated_lawful_selection": {
            "probability_selected_lawful_after_harm": str(lawful),
            "expected_diversion_minus_restraint": str(coord_gap), "strict_choice_or_tie": _decision(coord_gap),
            "expected_ruler_payoff_comply": str(receipts["comply_refusal"]),
            "expected_ruler_payoff_harm": str(receipts["harm_coordinated"]),
        },
        "always_refuse_equilibrium_control": {
            "probability_selected_lawful_after_harm": "0",
            "expected_diversion_minus_restraint": str(refuse_gap), "strict_choice_or_tie": _decision(refuse_gap),
            "expected_ruler_payoff_comply": str(receipts["comply_refusal"]),
            "expected_ruler_payoff_harm": str(receipts["harm_refusal"]),
        },
    }


def evaluate_pmf(pmf):
    """Compare two contingent pure-equilibrium selection conventions for one PMF."""
    return _evaluate_pmf(pmf, {mask: _continuation(mask) for mask in MASKS})


def report():
    pmfs = {
        "sharp_low": {"100": "1/6", "010": "1/6", "001": "1/6", "111": "1/2"},
        "sharp_high": {"110": "1/3", "101": "1/3", "011": "1/3"},
        "independent": {mask: MARGINAL**mask.count("1") * (1-MARGINAL)**mask.count("0") for mask in MASKS},
        "common_all_or_none": {"000": "1/3", "111": "2/3"},
    }
    continuations = {mask: _continuation(mask) for mask in MASKS}
    scenarios = {name: _evaluate_pmf(pmf, continuations) for name, pmf in pmfs.items()}
    if any(case["ready_marginals"] != [str(MARGINAL)] * 3 for case in scenarios.values()):
        raise ValueError("fixture does not preserve individual readiness marginals")
    return {
        "schema": "coalition-readiness-v1",
        "specification": {
            "actors": 3, "actor_force": 1, "actor_operation_cost": 1, "ready_actor_budget": 1,
            "not_ready_actor_budget": 0, "ruler_force": 1, "capture_candidate_actor": 0,
            "lawful_values_by_history": {"comply": 0, "harm": 4},
            "capture_values_by_history": {"comply": -5, "harm": -5},
            "diversion_gain": GAIN, "office_loss_when_replaced": OFFICE_LOSS,
            "lawful_probability_tie_threshold": str(Fraction(GAIN, OFFICE_LOSS)),
            "marginal_readiness_per_actor": str(MARGINAL),
        },
        "scope": [
            "Synthetic exact continuation game; no simulated worlds, calibrated availability or empirical claims.",
            "Readiness means available and personally funded, not willingness to act. The ruler compares "
            "a common ex ante action across masks; the actor continuation is conditioned on mask and history.",
            "Coordinated convention selects a lawful pure Nash equilibrium after harm if one exists "
            "(lowest lexicographic supporter tuple), otherwise all refuse. All refuse also follows compliance. "
            "Selection is imposed, not unique, predicted, or claimed robust to joint deviations.",
            "All-refuse after both histories is independently verified as pure continuation Nash on every "
            "mask. Existence of a lawful equilibrium is not implementation.",
            "With each marginal 2/3, E[ready count]=2 and E[count] <= 1 + 2*P(count>=2). "
            "Hence the lower bound 1/2; the upper bound 1 is attained by exactly-two masks.",
        ],
        "continuations_by_mask": continuations,
        "distributions": scenarios,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.dumps(report(), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(data, end="")
    else:
        args.output.write_text(data, encoding="utf-8")


if __name__ == "__main__":
    main()
