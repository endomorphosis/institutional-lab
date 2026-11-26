"""Counterfactual cash ledger for one parcel and several competing options.

The input headroom is the nonnegative category cap less unchanged senior taxes
(floored at zero). Only the first option's claim changes. Ignore cent rounding,
collections and other categories; do not interpret these cases as actual bills.
"""

import json
from fractions import Fraction


def _exact(value):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError("amounts and reimbursement shares must be exact")
    return Fraction(value)


def _bill(claims, headroom):
    total = sum(claims)
    scale = min(Fraction(1), headroom / total) if total else Fraction(1)
    return tuple(scale * claim for claim in claims)


def compare(headroom, claims, increase, shares):
    """Compare pre/post assessments and exact internal reimbursement.

    claims[0] is the initiating fund. Entries in shares correspond one-to-one
    with the remaining claims. All amounts must be integers or Fractions.
    """
    headroom, increase = map(_exact, (headroom, increase))
    claims, shares = tuple(map(_exact, claims)), tuple(map(_exact, shares))
    if not claims or len(shares) != len(claims) - 1:
        raise ValueError("expected an initiator and one share per rival")
    if min(headroom, increase, *claims) < 0 or any(not 0 <= x <= 1 for x in shares):
        raise ValueError("claims and headroom must be nonnegative; shares must be in [0,1]")

    old = _bill(claims, headroom)
    new = _bill((claims[0] + increase, *claims[1:]), headroom)
    gross = new[0] - old[0]
    losses = tuple(before - after for before, after in zip(old[1:], new[1:]))
    transfers = tuple(loss * share for loss, share in zip(losses, shares))
    residual = tuple(loss - paid for loss, paid in zip(losses, transfers))
    return {
        "old_assessments": old,
        "new_assessments": new,
        "combined_tax_increase": sum(new) - sum(old),
        "initiator_gross_increase": gross,
        "rival_losses": losses,
        "rival_transfers": transfers,
        "rival_remaining_losses": residual,
        "initiator_net_increase": gross - sum(transfers),
    }


def report():
    """Fixed comparisons isolate the effect of changing the funded recipients."""
    return {
        "scope": "Synthetic parcels; exact dollars before statutory rounding or collection effects.",
        "claim_order": ["initiator", "protected_rival", "other_rival"],
        "old_claims": [80, 40, 40],
        "initiator_claim_increase": 60,
        "cases": [
            {
                "headroom": headroom,
                "reimbursement_shares": shares,
                **compare(headroom, (80, 40, 40), 60, shares),
            }
            for headroom, shares in (
                (160, (0, 0)),
                (160, (1, 0)),
                (160, (1, 1)),
                (180, (1, 1)),
            )
        ],
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
