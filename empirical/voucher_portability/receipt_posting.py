"""Keep cleared HAP, accounting postings, and focal claim attribution distinct."""

import json
from typing import NamedTuple


SANFORD = {
    "url": "https://www.hudoig.gov/sites/default/files/documents/audit-reports/2012-1002.pdf#page=13",
    "report": "2012-AT-1002",
    "issue_date": "2011-10-28",
    "pdf_pages": [13, 14],
    "filename": "sanford.pdf",
    "bytes": 3315618,
    "sha256": "c0ce56fd18abebec8e200f751db163f85f4c67679aca3e27d0adf4f637206460",
}

ELIGIBILITY = ("focal_only", "other_only", "either")


class Receipt(NamedTuple):
    """An independently cleared, distinct deposit and its remittance restriction."""

    key: str
    cents: int
    eligible: str | None


class Window(NamedTuple):
    """One same-scope reconciliation; None means unavailable, never zero."""

    receipts: tuple[Receipt, ...] | None
    gl_posted_cents: int | None
    subsidiary_posted_cents: int | None
    focal_unpaid_cents: int | None
    other_unpaid_cents: int | None
    same_cutoff_and_scope: bool
    closed_divisible_allocation: bool


def _whole(value):
    return type(value) is int and value >= 0


def diagnose(w: Window) -> dict:
    """Return conditional sharp focal bounds without using postings as match evidence.

    Book fields describe postings of the identified pool if known. They do
    not say which claim was credited. Neither book is netted against cash.
    Separate observed bulk amounts can be reported even without a match.
    """
    for value in (w.gl_posted_cents, w.subsidiary_posted_cents,
                  w.focal_unpaid_cents, w.other_unpaid_cents):
        if value is not None and not _whole(value):
            raise ValueError("use nonnegative whole cents or None")
    if type(w.same_cutoff_and_scope) is not bool or type(w.closed_divisible_allocation) is not bool:
        raise ValueError("scope attestations must be explicit booleans")

    seen = set()
    totals = dict.fromkeys(ELIGIBILITY, 0)
    all_links_known = True
    bank = None
    if w.receipts is not None:
        if not isinstance(w.receipts, tuple):
            raise ValueError("use a tuple of cleared receipts or None")
        bank = 0
        for r in w.receipts:
            if (not isinstance(r, Receipt) or not isinstance(r.key, str) or
                    not r.key.strip() or r.key != r.key.strip() or r.key in seen):
                raise ValueError("distinct nonempty canonical cleared-receipt keys required")
            seen.add(r.key)
            if not _whole(r.cents) or not r.cents or (r.eligible is not None and r.eligible not in ELIGIBILITY):
                raise ValueError("each receipt needs positive cents and known or unavailable eligibility")
            bank += r.cents
            if r.eligible is None:
                all_links_known = False
            else:
                totals[r.eligible] += r.cents

    result = {"status": "insufficient_evidence",
              "cleared_received_cents": bank,
              "general_ledger_posted_cents": w.gl_posted_cents,
              "subsidiary_ledger_posted_cents": w.subsidiary_posted_cents,
              "focal_attributable_cents_bounds": None}
    if not w.same_cutoff_and_scope or None in (bank, w.focal_unpaid_cents, w.other_unpaid_cents):
        return result
    if not w.closed_divisible_allocation or not all_links_known:
        result["status"] = "allocation_scope_not_established"
        return result
    f, o, e = (totals[k] for k in ELIGIBILITY)
    a, b = w.focal_unpaid_cents, w.other_unpaid_cents
    if f > a or o > b or bank > a + b:
        result["status"] = "inconsistent_closed_allocation"
        return result
    lo = f + max(0, e - (b - o))
    hi = min(a, f + e)
    return result | {"status": "conditional_focal_bounds", "focal_attributable_cents_bounds": [lo, hi]}


def source_summary() -> dict:
    """Public audit aggregate, not a fully enumerated receipt pool."""
    return {
        "source": SANFORD,
        "program": "interagency HAP reimbursement, not administrative fees",
        "identified_unposted_received_dollars_strictly_greater_than": 39000,
        "postings_of_identified_deposits_dollars": {"general_ledger": 0, "subsidiary_receivable_ledger": 0},
        "no_deposit_roster_or_unit_month_allocation_released_in_this_finding": True,
        "same_cohort_denominator_dollars": None,
        "focal_attributable_cents_bounds": None,
    }


def report() -> dict:
    linked = Window((Receipt("r1", 6000, "focal_only"), Receipt("r2", 9000, "either")),
                    0, 0, 10000, 15000, True, True)
    variants = {
        "supported_remittance_restriction": linked,
        "either_destination": linked._replace(receipts=(Receipt("r1", 6000, "either"), linked.receipts[1])),
        "books_updated_same_cash_and_evidence": linked._replace(gl_posted_cents=15000, subsidiary_posted_cents=15000),
        "unknown_first_remittance": linked._replace(receipts=(Receipt("r1", 6000, None), linked.receipts[1])),
        "scope_incomplete": linked._replace(closed_divisible_allocation=False),
        "books_only_bank_unobserved": linked._replace(receipts=None),
        "forced_amount_exceeds_cap": linked._replace(focal_unpaid_cents=5000),
    }
    synthetic = {}
    for label, w in variants.items():
        receipts = None if w.receipts is None else [r._asdict() for r in w.receipts]
        synthetic[label] = {"inputs": w._asdict() | {"receipts": receipts}, "diagnosis": diagnose(w)}
    return {"historical_audit": source_summary(),
            "synthetic_only": synthetic,
            "boundary": "not a payment rate, clearing date estimate, fee estimate, causal or regime result"}


def pretty() -> str:
    return json.dumps(report(), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(pretty(), end="")
