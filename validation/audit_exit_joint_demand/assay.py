"""Exact joint demand and two-destination settlement after audit silence."""

from fractions import Fraction as F
from itertools import product
import json

from validation.audit_silence_attention.assay import audit_inputs
from validation.informative_audit_silence.assay import GAIN, probability
from validation.procurement_exit.assay import RANKINGS, SOURCE_RECEIPT, settle

NAMES = tuple(h for h, _ in RANKINGS)
FLEXIBLE_FIRST = (0, 1, 2)
RESTRICTED_FIRST = (2, 0, 1)
SUBSETS = tuple(product((0, 1), repeat=3))


def iid(q):
    q = probability(q)
    return {bits: q ** sum(bits) * (1 - q) ** (3 - sum(bits)) for bits in SUBSETS}


def common(q):
    q = probability(q)
    return {(0, 0, 0): 1 - q, (1, 1, 1): q}


def minimum_overlap(q):
    """Construct the smallest feasible overlap of h1 and h3, with h2 independent."""
    q = probability(q)
    c = max(F(0), 2 * q - 1)
    pair = {(0, 0): 1 - 2 * q + c, (0, 1): q - c, (1, 0): q - c, (1, 1): c}
    return {(a, b, d): mass * (q if b else 1 - q)
            for (a, d), mass in pair.items() for b in (0, 1)}


def evaluate(joint, priority=FLEXIBLE_FIRST, capacity=(1, 1)):
    if set(joint) - set(SUBSETS):
        raise ValueError("Joint states must be length-three application indicators")
    weights = {bits: probability(mass) for bits, mass in joint.items()}
    if sum(weights.values()) != 1:
        raise ValueError("Joint states must have total probability one")
    if sorted(priority) != [0, 1, 2]:
        raise ValueError("Priority must rank every resident exactly once")
    observed, _ = audit_inputs()
    exp_moves = {h: F(0) for h in NAMES}
    exp_blocked = {h: F(0) for h in NAMES}
    exp_vacancy = {"B": F(0), "C": F(0)}
    for bits, mass in weights.items():
        # Empty ranking suppresses applications but keeps the household at the source.
        rankings = [RANKINGS[i] if bits[i] else (NAMES[i], ()) for i in priority]
        result = settle(True, capacity, rankings)
        for resident, _ in result["moves"]:
            exp_moves[resident] += mass
        for resident in result["blocked"]:
            exp_blocked[resident] += mass
        for place, seats in result["remaining_vacancies"].items():
            exp_vacancy[place] += mass * seats

    moves = sum(exp_moves.values())
    losses = [law["silence"] * SOURCE_RECEIPT * moves for law in observed]
    advantage = GAIN - (losses[1] - losses[0])
    return {
        "marginal_apply_given_silence": dict(zip(NAMES, (
            sum(mass for bits, mass in weights.items() if bits[i]) for i in range(3)
        ))),
        "joint_h1_h3_apply": sum(mass for bits, mass in weights.items() if bits[0] and bits[2]),
        "joint_all_apply": weights.get((1, 1, 1), F(0)),
        "state_probabilities": {"".join(map(str, bits)): weights.get(bits, F(0))
                                for bits in SUBSETS},
        "moves_given_silence": moves, "moves_by_household_given_silence": exp_moves,
        "blocked_by_household_given_silence": exp_blocked,
        "vacancies_by_destination_given_silence": exp_vacancy,
        "lawful_split_receipt_losses": losses, "split_advantage": advantage,
        "strict_choice": "split" if advantage > 0 else "lawful" if advantage < 0 else "tie",
    }


def report():
    q = F(4, 5)
    return {
        "scope": "synthetic fixed-prior contest; one within-market draw per silent audit",
        "marginal_sensitivity": [
            {"marginal": x, "common": evaluate(common(x))["strict_choice"],
             "min_overlap": evaluate(minimum_overlap(x))["strict_choice"]}
            for x in (F(27, 35) - F(1, 1000), F(27, 35), q, F(31, 35), F(31, 35) + F(1, 1000))
        ],
        "controls": {
            "common": evaluate(common(q)),
            "independent": evaluate(iid(q)),
            "minimum_overlap": evaluate(minimum_overlap(q)),
            "independent_restricted_first": evaluate(iid(q), RESTRICTED_FIRST),
            "minimum_overlap_zero_vacancies": evaluate(minimum_overlap(q), capacity=(0, 0)),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
