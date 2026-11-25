"""Same disclosure and settlements, different rights after removal."""

from fractions import Fraction as F
import json

from validation.procurement_exit.assay import SOURCE_RECEIPT, settle
from validation.shared_receipt_stake.assay import (
    FRAGMENTED, GAIN, LAWFUL, STAKE, outcome_masses,
)


def evaluate(retained, removal, disclosed, joint, capacity=(1, 1), stake=STAKE):
    rho = F(retained)
    if not 0 <= rho <= 1:
        raise ValueError("Ownership fraction must be in [0, 1]")
    incumbent = successor = source_receipt_shift = F(0)
    for (removed, released), mass in outcome_masses(removal, disclosed, joint).items():
        moved = len(settle(released, capacity)["moves"])
        shift = SOURCE_RECEIPT * moved
        if not 0 <= shift <= stake:
            raise ValueError("Exit shift must fit within the source stake")
        current = stake - shift
        incumbent_share = rho if removed else F(1)
        incumbent += mass * current * incumbent_share
        successor += mass * current * (1 - incumbent_share)
        source_receipt_shift += mass * shift
    return {
        "incumbent_retained_receipts": incumbent,
        "successor_receipts": successor,
        "source_receipt_shift": source_receipt_shift,
        "incumbent_loss": stake - incumbent,
    }


def pairing(retained, j_lawful, j_fragmented, capacity=(1, 1)):
    lawful = evaluate(retained, LAWFUL, LAWFUL, j_lawful, capacity)
    fragmented = evaluate(retained, FRAGMENTED, FRAGMENTED, j_fragmented, capacity)
    advantage = GAIN - fragmented["incumbent_loss"] + lawful["incumbent_loss"]
    return {
        "lawful": lawful, "fragmented": fragmented, "split_advantage": advantage,
        "choice": "split" if advantage > 0 else "lawful" if advantage < 0 else "tie",
    }


def advantage_row(retained):
    return {
        "coincident": pairing(retained, LAWFUL, FRAGMENTED)["split_advantage"],
        "independent": pairing(retained, LAWFUL ** 2, FRAGMENTED ** 2)["split_advantage"],
        "disjoint": pairing(retained, 0, 0)["split_advantage"],
        "sharp_bounds": [pairing(retained, LAWFUL, 0)["split_advantage"],
                         pairing(retained, 0, FRAGMENTED)["split_advantage"]],
    }


def report():
    return {
        "scope": "synthetic rights over one continuation stake, not regime rankings",
        "gain": GAIN,
        "stake": STAKE,
        "rates_lawful_fragmented": [LAWFUL, FRAGMENTED],
        "retained_fraction_panel": {
            str(r): advantage_row(r)
            for r in (F(0), F("3/14"), F("1/4"), F("5/16"), F("1/2"), F(1))
        },
        "choice_at_quarter_retention": {
            "disjoint": pairing(F(1, 4), 0, 0),
            "best_feasible_overlap_for_deterrence": pairing(F(1, 4), LAWFUL, 0),
        },
        "strict_deterrence_retention_upper_exclusive": {
            "disjoint": F("3/14"), "some_admissible_overlap": F("5/16"),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=2, sort_keys=True))
