"""One post-transfer HAP cash deadline, with a separate legacy recovery clock."""

import json
from typing import NamedTuple

from .receipt_posting import SANFORD


GUIDE = {
    "url": "https://www.hud.gov/sites/dfiles/PIH/documents/HCV_Guidebook_Moves_and_Portability.pdf#page=27",
    "edition": "May 2019 Moves and Portability, section 7.6",
    "pdf_pages": [27, 28],
    "filename": "hud-moves-may2019.pdf",
    "bytes": 711898,
    "sha256": "c2b93c7d9f228af87ead37ac975307b8245e7599ea3573952f12e3745e65a6c5",
}


class CashReceipt(NamedTuple):
    """One distinct, independently attributed cash lot usable for this HAP."""

    key: str
    usable_day: int
    source: str
    cents: int


class Deadline(NamedTuple):
    """A closed-coverage window begins with the effective transfer."""

    effective_day: int | None
    due_day: int
    review_day: int
    units: int | None
    budget_authority_cents: int | None
    spendable_at_transfer_cents: int | None
    opening_legacy_claim_cents: int | None
    current_hap_due_cents: int | None
    receipts: tuple[CashReceipt, ...] | None
    matched_closed_window: bool


def _whole(x):
    return type(x) is int and x >= 0


def diagnose(w: Deadline) -> dict:
    """Calculate cash *usable by cutoff*, not authority or an observed HAP payment.

    Receipt identity and spendability are inputs, not inferred from posting
    or a transfer. Same day is inclusive. Late amounts affect only review
    receipts and legacy balance, never the deadline assessment.
    """
    if not (_whole(w.due_day) and _whole(w.review_day) and w.due_day <= w.review_day):
        raise ValueError("use ordered integer due and review days")
    optional = (w.effective_day, w.units, w.budget_authority_cents, w.spendable_at_transfer_cents,
                w.opening_legacy_claim_cents, w.current_hap_due_cents)
    if any(v is not None and not _whole(v) for v in optional) or w.units == 0:
        raise ValueError("use nonnegative whole days/cents or unavailable, and positive known units")
    if type(w.matched_closed_window) is not bool:
        raise ValueError("coverage attestation must be explicit")

    sources = ("current_hap_funding", "legacy_recovery")
    due, review = dict.fromkeys(sources, 0), dict.fromkeys(sources, 0)
    if w.receipts is not None:
        if not isinstance(w.receipts, tuple):
            raise ValueError("use a tuple of distinct receipt lots or None")
        seen = set()
        for r in w.receipts:
            if (not isinstance(r, CashReceipt) or not isinstance(r.key, str) or
                    not r.key.strip() or r.key.strip() != r.key or r.key in seen):
                raise ValueError("distinct nonempty canonical receipt keys required")
            seen.add(r.key)
            if (r.source not in sources or not _whole(r.cents) or not r.cents or
                    not _whole(r.usable_day) or r.usable_day > w.review_day):
                raise ValueError("invalid matched receipt, amount or usable day")
            if w.effective_day is not None and r.usable_day < w.effective_day:
                raise ValueError("prefunding is outside this matched post-transfer window")
            review[r.source] += r.cents
            if r.usable_day <= w.due_day:
                due[r.source] += r.cents

    result = {"status": "insufficient_evidence", "effective_day": w.effective_day,
              "units": w.units, "budget_authority_cents": w.budget_authority_cents,
              "at_due": None, "through_review": None}
    if w.effective_day is not None and w.effective_day > w.due_day:
        return result | {"status": "transfer_after_deadline"}
    if (not w.matched_closed_window or
            None in (w.effective_day, w.units, w.spendable_at_transfer_cents, w.opening_legacy_claim_cents,
                     w.current_hap_due_cents, w.receipts)):
        return result
    debt = w.opening_legacy_claim_cents
    before, by_review = due["legacy_recovery"], review["legacy_recovery"]
    if by_review > debt:
        return result | {"status": "legacy_recovery_exceeds_opening_claim"}
    base = w.spendable_at_transfer_cents + due["current_hap_funding"]
    available = base + before
    return result | {
        "status": "conditional_deadline_cash",
        "at_due": {"current_hap_funding_cents": due["current_hap_funding"],
                   "legacy_recovery_cents": before,
                   "legacy_claim_remainder_cents": debt - before,
                   "cash_usable_for_due_cents": available,
                   "cash_gap_for_due_cents": max(0, w.current_hap_due_cents - available),
                   "minimum_legacy_cash_needed_cents": max(0, w.current_hap_due_cents - base)},
        "through_review": {"receipts_by_type_cents": review,
                           "legacy_claim_remainder_cents": debt - by_review},
    }


def source_summary():
    return {
        "guide": {"source": GUIDE, "transfer_changes_units_and_budget_authority": True,
                  "billing_ends_at_unit_transfer": True,
                  "prior_amounts_due_remain_initial_pha_responsibility": True,
                  "not_a_payment_receipt": True},
        "historical_case": {"source": SANFORD, "pdf_page": 14,
                            "reported_program_transfer_effective": "2011-01-01",
                            "scope": "separate historical program transfer, not an observed section 7.6 petition",
                            "arrears_recovered_cents_from_this_transfer_finding": None,
                            "cash_available_at_due_date_cents": None},
    }


def report():
    w = Deadline(0, 10, 20, 1, 10000, 0, 6000, 10000,
                 (CashReceipt("future", 8, "current_hap_funding", 8000),
                  CashReceipt("old", 10, "legacy_recovery", 2000)), True)
    variants = {"legacy_cash_on_due_day": w,
                "same_legacy_cash_late": w._replace(receipts=(w.receipts[0], w.receipts[1]._replace(usable_day=11))),
                "authority_without_known_receipts": w._replace(receipts=None),
                "nonmatching_coverage": w._replace(matched_closed_window=False),
                "later_transfer": w._replace(effective_day=11, receipts=None)}
    synthetic = {}
    for name, state in variants.items():
        lots = None if state.receipts is None else [x._asdict() for x in state.receipts]
        synthetic[name] = {"inputs": state._asdict() | {"receipts": lots}, "diagnosis": diagnose(state)}
    return {"sources": source_summary(), "synthetic_only": synthetic,
            "boundary": "not observed HAP payment, agency solvency, sanctions reach, or a regime effect"}


def pretty():
    return json.dumps(report(), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(pretty(), end="")
