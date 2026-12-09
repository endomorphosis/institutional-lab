"""One already eligible cross-county tenancy, not a portability eligibility engine."""

from enum import Enum


class Route(str, Enum):
    BILLING = "billing"
    ABSORPTION = "absorption"
    RECIPROCAL = "reciprocal"


def _cents(name, value, *, positive=False):
    if type(value) is not int or value < int(positive):
        raise ValueError(f"{name} must be an integer number of cents ({'positive' if positive else 'nonnegative'})")


def compare_route(
    intended: Route,
    *,
    hap_due: int,
    origin_ready: int,
    host_ready: int,
    transfer_limit: int,
    origin_admin_award: int,
    billed_admin_accrual: int,
    inspection_accrual: int = 0,
    host_confirmed_shortfall: bool = False,
    reciprocal_applies: bool = False,
):
    """Trace a matched completed move and a single by-due HAP snapshot.

    Readies are independently usable balances for this claim, not budget
    authorizations or unrelated cash; host ready excludes the matched transfer.
    The limit is the portion of a valid HAP-only claim that can settle by due,
    not a ceiling on the legal obligation. Inspection accrual is an external,
    aggregate origin-to-host assumption for this example, never a HAP credit.
    """
    if not isinstance(intended, Route):
        raise ValueError("intended route must use Route")
    if type(host_confirmed_shortfall) is not bool or type(reciprocal_applies) is not bool:
        raise ValueError("supply explicit Boolean scenario assumptions")
    _cents("hap_due", hap_due, positive=True)
    for name, value in (
        ("origin_ready", origin_ready), ("host_ready", host_ready),
        ("transfer_limit", transfer_limit), ("origin_admin_award", origin_admin_award),
        ("billed_admin_accrual", billed_admin_accrual), ("inspection_accrual", inspection_accrual),
    ):
        _cents(name, value)
    if intended is Route.RECIPROCAL and (not reciprocal_applies or host_confirmed_shortfall):
        raise ValueError("reciprocal case requires established applicability and no modeled shortfall interaction")
    if inspection_accrual and intended is not Route.RECIPROCAL:
        raise ValueError("reciprocal inspection reconciliation is not ordinary portability billing")

    route = (Route.BILLING if intended is Route.ABSORPTION and host_confirmed_shortfall else intended)
    billed = route is Route.BILLING
    absorbed = route is Route.ABSORPTION
    reciprocal = route is Route.RECIPROCAL
    claim = hap_due if billed else 0
    received = min(claim, origin_ready, transfer_limit)
    ready = origin_ready if reciprocal else host_ready + received
    paid = min(hap_due, ready)
    admin_credit = 0 if absorbed else origin_admin_award
    admin_bill = billed_admin_accrual if billed else 0
    return {
        "intended_route": intended.value,
        "resolved_route": route.value,
        "geographic_moves_given": 1,
        "hap_budget_source": "host" if absorbed else "origin",
        "voucher_administrator": "origin" if reciprocal else "host",
        "scheduled_owner_payor": "origin" if reciprocal else "host",
        "inspector_in_matched_case": "host",
        "hap_due_cents": hap_due,
        "interagency_hap_claim_cents": claim,
        "interagency_hap_received_by_due_cents": received,
        "interagency_hap_open_at_due_cents": claim - received,
        "owner_paid_by_due_cents": paid,
        "owner_unpaid_at_due_cents": hap_due - paid,
        "origin_gross_admin_credit_cents": admin_credit,
        "origin_interagency_admin_fee_accrual_cents": admin_bill,
        "aggregate_inspection_due_from_origin_cents": inspection_accrual,
        "origin_voucher_admin_accrual_before_labor_cents": admin_credit - admin_bill,
    }
