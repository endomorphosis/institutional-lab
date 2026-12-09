"""Three matched physical moves, separately pinned institutional documents."""

import json

from institutional_lab.mobility_funding_routes import Route, compare_route


SOURCES = {
    "homeforward_plan": {
        "url": "https://www.homeforward.org/wp-content/uploads/2026/05/Section-8-Admin-Plan-March-2026.pdf#page=65",
        "filename": "homeforward.pdf", "revision": "2026-03", "pdf_pages": [65, 66, 67, 68, 69, 70],
        "printed_pages": ["1-19", "1-20", "1-21", "1-22", "1-23", "1-24"],
        "bytes": 6194997, "sha256": "cbe91884d70ff30ac1dfacb76660f638c72460cc908e6bbe800bf6f2911258fb",
    },
    "hud_shortfall": {
        "url": "https://www.hud.gov/sites/default/files/hudclips/documents/PIH-2026-12.pdf#page=48",
        "filename": "hud-shortfall.pdf", "notice": "PIH 2026-12 Rev 2", "date": "2026-06-09",
        "pdf_page": 48, "printed_page": "B4", "section": "Appendix B II.E",
        "bytes": 597832, "sha256": "c467c517615bc8eb55d82168a11d34eb47fb21fe6795aeffed16807c4d8623e2",
    },
    "hud_billing": {
        "url": "https://www.hud.gov/sites/documents/16-09pihn.pdf#page=37",
        "filename": "hud-portability.pdf", "notice": "PIH 2016-09", "pdf_page": 37,
        "printed_page": 37, "section": "15.a",
        "bytes": 685820, "sha256": "dcbb00f3c4e944339587f9327fb7f930e1e6d501f7d7b2d10d337aa6f07b1df4",
    },
    "montgomery_county_hoc_update": {
        "url": "https://www.hocmc.org/housing-opportunities/housing-rental-assistance-programs/housing-choice-voucher-program/housing-choice-voucher-program-update/",
        "observation": "Agency reports no incoming absorption, existing participants can relocate, most new vouchers paused.",
        "scope": "public policy report, not a joined case/payment ledger or durable raw HTML pin",
    },
}
MATCHED = dict(hap_due=10000, origin_ready=10000, host_ready=10000,
               transfer_limit=10000, origin_admin_award=5000, billed_admin_accrual=1000)


def report():
    def row(route, **kw):
        return compare_route(route, **(MATCHED | kw))

    return {
        "schema": "institutional-lab/mobility-funding-routes/v1",
        "institutional_sources": SOURCES,
        "source_scope": {
            "agreement_effective_design": "2012-07-01",
            "voucher_issuer_can_continue_across_county_boundary": True,
            "gross_admin_fee_retention_with_separate_inspection_reconciliation": True,
            "agreement_usage_or_current_case_applicability_observed": None,
            "actual_owner_or_interagency_settlement_observed": None,
            "ordinary_existing_bill_duty_survives_shortfall": True,
            "shortfall_effect_on_reciprocal_contract_observed": None,
        },
        "synthetic_only": {
            "matched_parameters_cents": MATCHED,
            "matched": {
                "billing": row(Route.BILLING),
                "absorption": row(Route.ABSORPTION),
                "reciprocal": row(Route.RECIPROCAL, reciprocal_applies=True),
            },
            "confirmed_host_shortfall_ordinary": row(Route.ABSORPTION, host_confirmed_shortfall=True),
            "late_but_owner_paid": row(Route.BILLING, transfer_limit=0),
            "late_and_owner_gap": row(Route.BILLING, transfer_limit=0, host_ready=8000),
            "separate_inspection_reconciliation_control": row(Route.RECIPROCAL, reciprocal_applies=True,
                                                             inspection_accrual=300),
        },
        "boundary": "given completed move; separate accrual, cash and route roles; no observed credit effect or regime inference",
    }


def pretty():
    return json.dumps(report(), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(pretty(), end="")
