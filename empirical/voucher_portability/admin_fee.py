"""One CY 2026 portability admin-fee unit-month; schedule is not settlement."""

from datetime import date
from fractions import Fraction
from math import floor
import json

HUD = {
    "url": "https://www.hud.gov/sites/default/files/PIH/documents/CY2026-HCV-PortabilityAFDescription.pdf",
    "label": "October 2026 publication, pages 1–2",
    "filename": "cy2026-portability-fee.pdf",
    "bytes": 76376,
    "sha256": "7c9b2519a0ff034cde9f677076d044e3579215cdcd63b6e493d163c4559e0d73",
}
CFR = "https://www.govinfo.gov/content/pkg/CFR-2025-title24-vol4/xhtml/CFR-2025-title24-vol4-part982-subpartH.html"
FACTOR = (88634,) * 3 + (85634,) * 3 + (85000,) * 6  # numerator over 100,000


def _nonnegative_integer(value):
    return type(value) is int and value >= 0


def default_quote(origin, host, factor_month):
    """Both Column B inputs are integer cents; reference month is not an invoice date."""
    if not (_nonnegative_integer(origin) and _nonnegative_integer(host)):
        raise ValueError("Column B inputs must be integer cents")
    if not (type(factor_month) is int and 1 <= factor_month <= 12):
        raise ValueError("CY 2026 source factor month must be 1 through 12")
    origin80 = Fraction(4 * origin, 5)
    cap = min(origin80, host)
    amount = cap * Fraction(FACTOR[factor_month - 1], 100_000)
    return {
        "factor_month": factor_month,
        "factor_numerator_of_100000": FACTOR[factor_month - 1],
        "marked_estimated_in_table": factor_month >= 7,
        "binding_cap": "both" if origin80 == host else "origin" if origin80 < host else "host",
        "unrounded_fee_cents": str(amount),
        "rounded_fee_cents": floor(amount + Fraction(1, 2)),
    }


def unit_month(origin, host, factor_month, *, billing, hap_on_first, terms,
               service_month, through, credit_cents=None, assumed_processing_cents=None):
    """A snapshot; unknown observations stay unknown and credited cash is a separate input."""
    if billing not in ("billed", "absorbed", "unknown") or terms not in ("default", "other", "unknown"):
        raise ValueError("unknown billing or terms label")
    if hap_on_first is not None and type(hap_on_first) is not bool:
        raise ValueError("expected a verified first-day flag or unknown")
    if (type(service_month) is not date or type(through) is not date or service_month.year != 2026
            or service_month.day != 1 or through < service_month):
        raise ValueError("require CY 2026 service-month start and a non-earlier evidence cutoff")
    if any(v is not None and not _nonnegative_integer(v)
           for v in (credit_cents, assumed_processing_cents)):
        raise ValueError("credits and assumed costs must be nonnegative integer cents or unknown")
    quote = default_quote(origin, host, factor_month)
    schedule, state = None, "insufficient_evidence"
    if billing == "absorbed" or hap_on_first is False:
        schedule, state = 0, "not_a_default_billed_unit_month"
    elif billing == "billed" and hap_on_first is True:
        if terms == "default":
            schedule, state = quote["rounded_fee_cents"], "default_quote"
        elif terms == "other":
            state = "agreement_outside_default_formula"
    # These are only two counterparties' fee and stipulated processing lines.
    # They do not include HUD funding, housing assistance, or other cash flows.
    isolated = None
    if billing == "billed" and hap_on_first is True and credit_cents is not None and assumed_processing_cents is not None:
        isolated = {"origin_fee_flow_cents": -credit_cents,
                    "host_fee_less_assumed_cost_cents": credit_cents - assumed_processing_cents,
                    "combined_cents": -assumed_processing_cents}
    return {"service_month_start": service_month.isoformat(), "observed_through": through.isoformat(),
            "billing": billing, "hap_on_first": hap_on_first, "terms": terms,
            "origin_column_b_cents": origin, "host_column_b_cents": host,
            "reference_quote": quote, "schedule_status": state, "default_fee_cents": schedule,
            "recorded_credit_cents": credit_cents, "assumed_processing_cents": assumed_processing_cents,
            "isolated_fee_and_cost_lines": isolated}


def report():
    def row(month, credit=None, *, through=date(2027, 1, 5), **override):
        arguments = dict(billing="billed", hap_on_first=True, terms="default",
                         service_month=date(2026, month, 1), through=through,
                         credit_cents=credit, assumed_processing_cents=3600)
        return unit_month(6059, 4205, month, **(arguments | override))

    return {
        "source": {"hud_guidance": HUD, "regulation_edition_and_scope": "2025 CFR §982.355(e)(3)",
                   "regulation": CFR, "printed_example_only_cents": 3574,
                   "factors": [{"month": i, "numerator_of_100000": p, "marked_estimated_in_table": i >= 7}
                               for i, p in enumerate(FACTOR, 1)]},
        "reported_not_estimated": "No agency invoices, cash, expenses, move outcomes, or fitted parameters",
        "synthetic_fixed_processing_costs": {
            "assume_full_default_settlement_by_cutoff": [row(m, default_quote(6059, 4205, m)["rounded_fee_cents"])
                                                          for m in (1, 4, 12)],
            "december_credit_not_observed": row(12),
            "december_verified_no_credit_yet": row(12, 0, through=date(2026, 12, 8)),
            "not_under_hap_on_first": row(12, hap_on_first=False),
            "absorbed": row(12, billing="absorbed"),
            "unknown_first_day": row(12, hap_on_first=None),
            "different_terms": row(12, 3800, terms="other"),
        },
    }


def pretty():
    return json.dumps(report(), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(pretty(), end="")
