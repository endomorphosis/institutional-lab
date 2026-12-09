"""Existing billed HAP change: recognized authority versus already matched cash."""

NOTICE_BUSINESS_DAYS = 10


def review_change(
    old_hap: int,
    changed_hap: int,
    periods: int,
    origin_paid: int,
    *,
    notice_business_days: int | None,
    linked_old_rate_periods: int | None = None,
):
    """Review one accepted amount change, in whole periods, after filing.

    The receipt total is attributable to this case and these periods, before
    future offsets. A confirmed old-rate period is a period on which only the
    old baseline may be charged after late upward notification. That count is
    independent evidence, not computed from an elapsed-day scalar. Supply
    the elapsed day for compliance with required notification, not merely
    a receipt timestamp. Unknown
    notice timing means unknown timeliness of the accepted notice, not proven
    absence. No calendar, proration, new portability, fees, or cash recovery.
    """
    for name, value in (("old_hap", old_hap), ("changed_hap", changed_hap),
                        ("periods", periods), ("origin_paid", origin_paid)):
        if type(value) is not int or value < int(name == "periods"):
            raise ValueError(f"{name} must be a nonnegative integer (positive for periods)")
    if notice_business_days is not None and (type(notice_business_days) is not int or notice_business_days < 0):
        raise ValueError("elapsed notice business days must be nonnegative or unknown")
    status = ("unverified" if notice_business_days is None else
              "timely" if notice_business_days <= NOTICE_BUSINESS_DAYS else "late")
    upward = changed_hap > old_hap
    if linked_old_rate_periods is not None and (
        type(linked_old_rate_periods) is not int or not 0 <= linked_old_rate_periods <= periods
        or status != "late" or not upward
    ):
        raise ValueError("old-rate count requires a verified late increase and falls within the horizon")

    delta = max(0, changed_hap - old_hap)
    owner = periods * changed_hap
    if not upward or status == "timely":
        first, step, size = owner, 0, 1
    elif linked_old_rate_periods is not None:
        first, step, size = owner - linked_old_rate_periods * delta, 0, 1
    else:
        first, step, size = periods * old_hap, delta, periods + 1
    last = first + step * (size - 1)

    def at(authorized):
        return {
            "authorized_hap_cents": authorized,
            "owner_cost_above_authority_cents": owner - authorized,
            "authorized_unpaid_cents": max(0, authorized - origin_paid),
            "excess_cash_subject_to_offset_cents": max(0, origin_paid - authorized),
        }

    return {
        "direction": "increase" if upward else "decrease" if changed_hap < old_hap else "unchanged",
        "notice_status": status,
        "linked_old_rate_periods": linked_old_rate_periods,
        "host_paid_owner_cents": owner,
        "attributed_origin_hap_cash_cents": origin_paid,
        "signed_host_cash_gap_before_offsets_cents": owner - origin_paid,
        "identified_authorized_amount": size == 1,
        "authorized_amount_scenarios": {"first_cents": first, "step_cents": step, "count": size},
        "at_lowest_authorized": at(first),
        "at_highest_authorized": at(last),
    }
