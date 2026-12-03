"""Exact synthetic household liquidity, interim collateral, and service-window replay."""

import argparse
from dataclasses import asdict, dataclass
import json
from pathlib import Path


POLICIES = ("stay", "full_hold", "protected_hold")
REVIEW_RESULTS = ("cleared_inability", "cleared_compliance", "substantiated_refusal")
LEDGER_STAGES = (
    "after_hold_post", "after_service_cutoff", "after_certain_inflow",
    "after_invoice_cure_before_review", "after_final_review",
)


@dataclass(frozen=True)
class Terms:
    initial_cash: int
    essential_invoice: int
    later_inflow: int
    maximum_hold: int

    def __post_init__(self):
        if any(type(x) is not int or x < 0 for x in asdict(self).values()):
            raise ValueError("cash and invoice inputs must be nonnegative integers")
        if self.initial_cash + self.later_inflow < self.essential_invoice + self.maximum_hold:
            raise ValueError("matched fixture requires certain funding of both invoice and maximum final penalty")

    def posted(self, policy):
        if policy == "stay":
            return 0
        if policy == "full_hold":
            return min(self.initial_cash, self.maximum_hold)
        if policy == "protected_hold":
            return min(self.maximum_hold, max(0, self.initial_cash - self.essential_invoice))
        raise ValueError("unknown provisional policy")


@dataclass(frozen=True)
class Ledger:
    liquid: int
    held: int = 0
    invoice_paid: int = 0
    penalty_remitted: int = 0
    inflow_received: int = 0

    def verify(self, initial_cash):
        if any(type(x) is not int or x < 0 for x in asdict(self).values()):
            raise ValueError("invalid cash ledger balance")
        if self.liquid + self.held + self.invoice_paid + self.penalty_remitted != initial_cash + self.inflow_received:
            raise ValueError("cash conservation mismatch")


def replay(terms, policy, review_result):
    """Apply the same flag before an on-time service cutoff and a later correct review."""
    if type(terms) is not Terms:
        raise ValueError("terms must be validated Terms")
    if review_result not in REVIEW_RESULTS:
        raise ValueError("unknown adjudication result")
    b, d, y, h = terms.initial_cash, terms.essential_invoice, terms.later_inflow, terms.maximum_hold
    posted = terms.posted(policy)
    after_post = Ledger(liquid=b-posted, held=posted)
    accessible = after_post.liquid >= d
    timely = d if accessible else 0
    after_deadline = Ledger(liquid=after_post.liquid-timely, held=posted, invoice_paid=timely)
    arrears = d-timely
    after_inflow = Ledger(liquid=after_deadline.liquid+y, held=posted,
                          invoice_paid=timely, inflow_received=y)
    before_review = Ledger(liquid=after_inflow.liquid-arrears, held=posted,
                           invoice_paid=d, inflow_received=y)

    penalty = h if review_result == "substantiated_refusal" else 0
    deposit_applied = min(posted, penalty)
    released = posted-deposit_applied
    balance_due = penalty-deposit_applied
    close = Ledger(liquid=before_review.liquid+released-balance_due, invoice_paid=d,
                   penalty_remitted=penalty, inflow_received=y)
    states = dict(zip(LEDGER_STAGES, (after_post, after_deadline, after_inflow, before_review, close)))
    for state in states.values():
        state.verify(b)

    return {
        "policy": policy, "adjudicated_case": review_result, "same_flag_assumed": True,
        "placed_hold": posted, "short_of_maximum_hold": h-posted,
        "cash_required_for_service": d,
        "service_at_deadline": accessible,
        "initial_cash_insufficient_without_hold": b < d,
        "incremental_service_loss_from_hold": b >= d and not accessible,
        "timely_invoice_payment": timely, "late_invoice_payment": arrears,
        "final_penalty": penalty, "deposit_applied_to_penalty": deposit_applied,
        "deposit_released": released, "penalty_paid_from_liquid_at_review": balance_due,
        "final_liquid_cash": close.liquid,
        "ledger_endpoints": {stage: asdict(state) for stage, state in states.items()},
    }


def report():
    fixtures = []
    for b in (4, 5, 8, 9):
        terms = Terms(b, 5, 9, 4)
        scenarios = {case: {policy: replay(terms, policy, case) for policy in POLICIES}
                     for case in REVIEW_RESULTS}
        reference = scenarios["cleared_inability"]
        fixtures.append({
            "initial_cash": b,
            "preexisting_service_shortfall_without_hold": b < terms.essential_invoice,
            "full_hold_vs_protected_hold_collateral_difference": (
                reference["full_hold"]["placed_hold"] - reference["protected_hold"]["placed_hold"]
            ),
            "cases": scenarios,
        })
    return {
        "schema": "household-review-service-deadline-v1",
        "design": {"initial_cash_cases": [4, 5, 8, 9], "essential_invoice": 5,
                   "maximum_hold": 4, "later_certain_inflow": 9, "policies": list(POLICIES),
                   "adjudicated_cases": list(REVIEW_RESULTS), "ledger_stage_order": list(LEDGER_STAGES)},
        "scope": [
            "Synthetic flagged reference cases with correct final adjudication and certain later cash; "
            "not estimated rates, a policy recommendation, or a general proof of collectability.",
            "Underlying screened conduct is separate from the essential-service invoice. Cleared inability "
            "and cleared compliance have no final penalty; only substantiated willing refusal does.",
            "A late payment cures cash arrears at the same prescribed invoice amount but does not "
            "retroactively restore service access in the missed window.",
            "Protected hold reserves current invoice cash before posting provisional collateral; "
            "it can post less than the full hold. Terminal penalty collection is held fixed here, "
            "not proof that collateral has no value in other settings.",
            "All balances are exact cash units; no borrowing, fee, service valuation, or additional funds "
            "beyond the stated certain inflow.",
        ],
        "fixtures": fixtures,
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
