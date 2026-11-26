"""Identify a frozen-roll levy effect from matched loss evidence, not spending."""

import json

from empirical.regional_tax_base.same_roll_levy_bounds import _exact, bounds

BUDGET = ("https://www.portland.gov/budget/2026-2027-budget/documents/"
          "fy-26-27-adopted-budget-book-volume-1-0/download")
RESOLUTION = "https://www.portland.gov/council/documents/resolution/adopted/37710"


def payment_loss_interval(payment, share_min, share_max):
    """Invert an exact matched payment. None upper means no finite ceiling.

    Caller must establish that payment is for this assessment loss, on the
    same roll and scope. A budget estimate or mixed transfer does not qualify.
    """
    p, lo, hi = map(_exact, (payment, share_min, share_max))
    if not (p >= 0 and 0 <= lo <= hi <= 1):
        raise ValueError("invalid payment or reimbursement shares")
    if hi == 0:
        if p:
            raise ValueError("positive payment cannot come from zero shares")
        return 0, None
    return p / hi, p / lo if lo else None


def identify(old_rate, new_rate, recipient_rate, extended, imposed,
             measured_loss=None, rival_floor=0):
    """Return the compatible rate-only interval after optional matched evidence.

    Fixed recipient coverage and a common rate base imply a common
    proportional adjustment. measured_loss is a (lower, upper) interval for
    the causal old-rate minus new-rate recipient bill, not a historical change.
    Use None for an absent interval or for an unbounded upper endpoint.
    """
    a, b, c, g, t = map(_exact, (old_rate, new_rate, recipient_rate, extended, imposed))
    if not 0 < c <= a:
        raise ValueError("unchanged recipient rate must be positive and within the old City rate")
    lo, hi = bounds(a, b, g, t, rival_floor)["old_rate_imposed"]
    base_old = (a / b) * t
    # Invert the receipt identity to obtain the largest loss allowed by
    # the current combined roll totals under the prior model assumptions.
    feasible_low, feasible_high = (lo - base_old) * c / a, (hi - base_old) * c / a
    if measured_loss is not None:
        evidence_low, evidence_high = measured_loss
        evidence_low = _exact(evidence_low)
        evidence_high = _exact(evidence_high) if evidence_high is not None else feasible_high
        if evidence_low < 0 or evidence_high < evidence_low:
            raise ValueError("invalid or incompatible recipient loss interval")
        feasible_low = max(feasible_low, evidence_low)
        feasible_high = min(feasible_high, evidence_high)
        if feasible_high < feasible_low:
            raise ValueError("recipient loss contradicts the combined roll totals")
    old_min, old_max = base_old + (a / c) * feasible_low, base_old + (a / c) * feasible_high
    return {
        "compatible_recipient_loss": (feasible_low, feasible_high),
        "old_joint_assessment": (old_min, old_max),
        "new_joint_assessment": t,
        "incremental_joint_assessment": (t - old_max, t - old_min),
    }


def report():
    g, t = 123_890_699 + 35_627_425, 85_484_582 + 24_582_923
    payment = 823_829
    rates = ("1.2026", "1.8026", "0.4026")
    return {
        "citywide_budget_inputs_not_assessor_roll": {
            "fiscal_year": "2026–27",
            "budget": BUDGET,
            "budget_printed_pages": [85, 109],
            "resolution": RESOLUTION,
            "parks_receivable_before_delinquency_and_discount": 85_484_582,
            "childrens_receivable_before_delinquency_and_discount": 24_582_923,
            "parks_gross": 123_890_699,
            "childrens_gross": 35_627_425,
            "childrens_intracity_transfers_budgeted": payment,
            "rates_old_joint_new_joint_unchanged_recipient": rates,
        },
        "citywide_budget_calibration_not_an_empirical_effect": {
            "no_matched_loss_observed": identify(*rates, g, t),
            "hypothetical_transfer_is_exact_full_matched_loss": identify(
                *rates, g, t, payment_loss_interval(payment, 1, 1)
            ),
            "hypothetical_transfer_covers_half_to_all_of_matched_loss": identify(
                *rates, g, t, payment_loss_interval(payment, "1/2", 1)
            ),
        },
        "synthetic_same_payment_different_effect": {
            "combined_rates_before_after": [2, 3],
            "recipient_rate": 1,
            "extended_at_new_rate": 18,
            "imposed_at_new_rate": 12,
            "payment": 1,
            "full_share": identify(2, 3, 1, 18, 12, payment_loss_interval(1, 1, 1)),
            "half_share": identify(2, 3, 1, 18, 12, payment_loss_interval(1, "1/2", "1/2")),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=2, sort_keys=True))
