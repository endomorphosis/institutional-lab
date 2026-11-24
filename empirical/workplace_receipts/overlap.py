"""Bound focal receipts when home and workplace exits need not coincide."""

from dataclasses import dataclass
import json


@dataclass(frozen=True)
class Design:
    people: int
    home_exits: int
    work_exits: int
    residence_receipt: int
    workplace_receipt: int
    dual_claim_credit: int
    direct_gain: int

    def __post_init__(self):
        if any(type(n) is not int or not 0 <= n <= 10**12 for n in vars(self).values()):
            raise ValueError("All design values must be bounded nonnegative integers")
        if max(self.home_exits, self.work_exits) > self.people:
            raise ValueError("Departure margins cannot exceed the opening cohort")
        if self.dual_claim_credit > min(self.residence_receipt, self.workplace_receipt):
            raise ValueError("Credit cannot exceed the smaller of the two charges")


def _overlap_bounds(d):
    return max(0, d.home_exits+d.work_exits-d.people), min(d.home_exits, d.work_exits)


def evaluate(d, both_exits):
    """Return exact counterfactual cell counts and focal owner accounting."""
    lo, hi = _overlap_bounds(d)
    if type(both_exits) is not int or not lo <= both_exits <= hi:
        raise ValueError("Overlap outside sharp logical support")
    home_only = d.home_exits - both_exits
    work_only = d.work_exits - both_exits
    neither = d.people - home_only - work_only - both_exits
    dual = d.residence_receipt + d.workplace_receipt - d.dual_claim_credit
    opening = d.people * dual
    retained = (neither*dual + home_only*d.workplace_receipt
                + work_only*d.residence_receipt)
    lost = opening-retained
    return dict(
        cells=dict(both_exits=both_exits, home_only=home_only, work_only=work_only,
                   neither=neither),
        opening_receipts=opening, retained_receipts=retained, incremental_receipt_loss=lost,
        extraction_minus_restraint=d.direct_gain-lost,
    )


def bounds(d):
    """Sharp payoff bounds for fixed home and work margins with unknown overlap."""
    lo, hi = _overlap_bounds(d)
    most = evaluate(d, lo)
    least = evaluate(d, hi)
    low, high = least["extraction_minus_restraint"], most["extraction_minus_restraint"]
    return dict(
        overlap_interval=[lo, hi], extraction_margin_interval=[low, high],
        lowest_margin_witness=least, highest_margin_witness=most,
        restraint_can_be_strict=low < 0, restraint_must_be_strict=high < 0,
        extraction_can_be_strict=high > 0, extraction_must_be_strict=low > 0,
    )


def witness():
    options = (("additive", 0), ("partial_credit", 2), ("full_credit", 4))
    report = {}
    for name, credit in options:
        d = Design(2, 1, 1, 4, 4, credit, 2)
        report[name] = {"design": vars(d).copy(), **bounds(d)}
    return report


if __name__ == "__main__":
    print(json.dumps(witness(), sort_keys=True, indent=2))
