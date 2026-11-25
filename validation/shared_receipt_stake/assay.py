"""Joint audit-removal and disclosed-exit accounting with shared incumbent stake."""

from fractions import Fraction as F
import json

from validation.procurement_exit.assay import CAPACITY, GAIN, SOURCE_RECEIPT, settle


STAKE = 4
LAWFUL = F("1/20")
FRAGMENTED = F("2/5")


def overlap_range(removal, disclosed):
    c, e = map(F, (removal, disclosed))
    if not 0 <= c <= 1 or not 0 <= e <= 1:
        raise ValueError("Invalid marginal probability")
    return max(F(0), c + e - 1), min(c, e)


def outcome_masses(removal, disclosed, joint):
    c, e, j = map(F, (removal, disclosed, joint))
    lower, upper = overlap_range(c, e)
    if not lower <= j <= upper:
        raise ValueError("Infeasible removal/disclosure overlap")
    return {(False, False): 1 - c - e + j, (False, True): e - j,
             (True, False): c - j, (True, True): j}


def evaluate(removal, disclosed, joint, capacity, stake=STAKE):
    masses = outcome_masses(removal, disclosed, joint)
    total_loss = exit_marginal_loss = removal_loss = all_exit = F(0)
    for (removed, released), mass in masses.items():
        actual_moves = len(settle(released, capacity)["moves"])
        transfer = SOURCE_RECEIPT * actual_moves
        if not 0 <= transfer <= stake:
            raise ValueError("Model requires the receipt shift to fit inside incumbent stake")
        removal_loss += mass * stake * removed
        exit_marginal_loss += mass * transfer * (not removed)
        all_exit += mass * transfer
        total_loss += mass * (stake if removed else transfer)
    return {
        "removal_loss": removal_loss, "exit_loss_of_incumbent_if_retained": exit_marginal_loss,
        "incumbent_total_loss": total_loss, "source_receipt_shift": all_exit,
        "double_count_if_treated_as_separate": removal_loss + all_exit - total_loss,
    }


def pairing(j_lawful, j_fragmented, capacity=(1, 1)):
    honest = evaluate(LAWFUL, LAWFUL, j_lawful, capacity)
    fragmented = evaluate(FRAGMENTED, FRAGMENTED, j_fragmented, capacity)
    advantage = GAIN - fragmented["incumbent_total_loss"] + honest["incumbent_total_loss"]
    false_additive = (
        advantage - fragmented["double_count_if_treated_as_separate"]
        + honest["double_count_if_treated_as_separate"]
    )
    return {
        "overlaps_lawful_fragmented": [j_lawful, j_fragmented],
        "lawful": honest, "fragmented": fragmented,
        "split_advantage": advantage, "additive_counterfactual": false_additive,
        "choice": "fragmented" if advantage > 0 else "lawful" if advantage < 0 else "tie",
    }


def report():
    low_l, high_l = overlap_range(LAWFUL, LAWFUL)
    low_f, high_f = overlap_range(FRAGMENTED, FRAGMENTED)
    return {
        "stake": STAKE, "gain": GAIN,
        "marginal_rates_lawful_fragmented": [LAWFUL, FRAGMENTED],
        "scope": "synthetic incumbent continuation stake; disclosed exits can still settle after removal",
        "coincident": pairing(high_l, high_f),
        "disjoint": pairing(low_l, low_f),
        "independent": pairing(LAWFUL ** 2, FRAGMENTED ** 2),
        "sharp_advantage_bounds": [
            pairing(high_l, low_f)["split_advantage"],
            pairing(low_l, high_f)["split_advantage"],
        ],
        "full_destinations_control": [
            pairing(high_l, high_f, CAPACITY["full"])["split_advantage"],
            pairing(low_l, low_f, CAPACITY["full"])["split_advantage"],
        ],
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=2, sort_keys=True))
