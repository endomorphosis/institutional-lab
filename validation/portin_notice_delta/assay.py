"""Matched billing-change assay and documentary (not transaction) evidence."""

import json

from institutional_lab.portin_notice_delta import review_change


SOURCES = {
    "hud_notice": {
        "url": "https://www.hud.gov/sites/documents/16-09pihn.pdf#page=36",
        "filename": "hud-portability.pdf", "date": "2016-06-06", "notice": "PIH 2016-09",
        "section": "14.e", "pdf_pages": [36, 37], "printed_pages": [36, 37],
        "bytes": 685820, "sha256": "dcbb00f3c4e944339587f9327fb7f930e1e6d501f7d7b2d10d337aa6f07b1df4",
    },
    "hacc_adopted_plan": {
        "url": "https://dochub.clackamas.us/documents/drupal/8ee6f7d1-0c36-48e4-9677-336b95fb9858#page=437",
        "filename": "hacc-2026.pdf", "effective_plan_date": "2026-07-01", "board_date": "2026-04-09",
        "pdf_pages": [436, 437], "printed_pages": ["10-24", "10-25"],
        "bytes": 7969767, "sha256": "8fa45318a46232edecb5b946701a437781465cbcd2b36a914009a03253190ebc",
    },
}


def report():
    def row(new, day, old_periods=None, cash=40000):
        return review_change(10000, new, 4, cash, notice_business_days=day, linked_old_rate_periods=old_periods)

    return {
        "schema": "institutional-lab/portin-notice-delta/v1",
        "institutional_sources": SOURCES,
        "documentary_boundary": {
            "notice_window_business_days": 10,
            "increase_example": {
                "effective": "2016-10-01", "revised_forms_received": "2016-12-09",
                "first_increased_payment_month_in_hud_example": "2017-01",
            },
            "decrease_example": {
                "effective": "2016-10-01", "revised_forms_received": "2017-01-10",
                "illustrated_decrease_cents": 5000, "illustrated_future_offset_cents": 20000,
            },
            "empirically_paid_offsets_or_claims": None,
        },
        "synthetic_only": {
            "up_timely": row(12000, 10),
            "up_late_two_old_rate_periods": row(12000, 45, 2),
            "up_first_late_day_one_old_rate_period": row(12000, 11, 1),
            "up_late_link_unknown": row(12000, 45),
            "up_notice_timing_unknown": row(12000, None),
            "down_timely": row(8000, 10),
            "down_late": row(8000, 45),
            "unchanged_late": row(10000, 45),
            "up_same_authority_less_cash": row(12000, 45, 2, cash=30000),
        },
        "boundary": "given an accepted whole-period HAP change; no linked actual cash, date adjudication, migration, or political effect",
    }


def pretty():
    return json.dumps(report(), indent=2, sort_keys=True) + "\n"


if __name__ == "__main__":
    print(pretty(), end="")
