"""Reconcile reported funded cash and replay fixed flows without temporary loans."""

import json
import re
from pathlib import Path

from .extract import A1, KEYS, MONTHLY, MONTHS

HERE = Path(__file__).resolve().parent


def reconcile(raw):
    if set(raw) != set(KEYS):
        raise ValueError("Expected sixteen months plus the July 2026 revision")
    keys = set(A1) | set(MONTHLY)
    for release, r in raw.items():
        if set(r) != keys | {"url", "sha256"}:
            raise ValueError(f"{release}: unexpected fields")
        if not all(type(r[k]) is int for k in keys):
            raise ValueError(f"{release}: expected integer thousands")
        if not re.fullmatch(r"[0-9a-f]{64}", r["sha256"]):
            raise ValueError(f"{release}: invalid digest")
        if any(r[k] < 0 for k in ("end_cash", "end_debt", "unused_borrowable",
                                   "fiscal_start_cash", "fiscal_start_debt")):
            raise ValueError(f"{release}: a reported stock is negative")
        if r["combined_end_cash"] < r["end_cash"]:
            raise ValueError(f"{release}: combined cash below General Fund cash")
        if (r["fiscal_start_cash"] + r["ytd_receipts"] - r["ytd_disbursements"]
                + r["ytd_net_loans"] != r["end_cash"]
                or r["fiscal_start_debt"] + r["ytd_net_loans"] != r["end_debt"]):
            raise ValueError(f"{release}: FY-to-date cash or debt fails reconciliation")

    rows = []
    prior = None
    for month in MONTHS:
        release = "2026-07-revised" if month == "2026-07" else month
        r = raw[release]
        fiscal_start = month.endswith("-07")
        opening = (r["fiscal_start_cash"], r["fiscal_start_debt"])
        if prior is not None:
            prior_end = prior["end_cash"], prior["end_debt"]
            if fiscal_start and opening != prior_end:
                raise ValueError(f"{month}: fiscal carry differs from prior closing")
            if not fiscal_start and opening != (prior["fiscal_start_cash"], prior["fiscal_start_debt"]):
                raise ValueError(f"{month}: opening FY stock changed")
        start_cash, start_debt = opening if fiscal_start else prior_end
        for field in MONTHLY:
            prev_ytd = 0 if fiscal_start else prior[f"ytd_{field}"]
            if prev_ytd + r[field] != r[f"ytd_{field}"]:
                raise ValueError(f"{month}: monthly {field} fails YTD roll-forward")
        if (start_cash + r["receipts"] - r["disbursements"] + r["net_loans"] != r["end_cash"]
                or start_debt + r["net_loans"] != r["end_debt"]):
            raise ValueError(f"{month}: cash or debt fails monthly reconciliation")
        # Keep actual operating flows and the published FY opening cash fixed.
        # Do not redetermine spending, receipts, or repayment behavior.
        projected = r["fiscal_start_cash"] + r["ytd_receipts"] - r["ytd_disbursements"]
        rows.append({
            "month": month,
            "release": release,
            "month_start_cash": start_cash,
            "month_start_debt": start_debt,
            **{k: r[k] for k in (*MONTHLY, "end_cash", "end_debt", "unused_borrowable")},
            "combined_end_cash": r["combined_end_cash"],
            "fixed_flows_cash_without_ytd_loan_flow": projected,
            "fixed_flows_endpoint_gap": max(0, -projected),
        })
        prior = r
    return rows


def report(raw):
    rows = reconcile(raw)
    summaries = {}
    for fiscal_year, group in (("2025-26", rows[:12]), ("2026-27_partial", rows[12:])):
        quarter_end = [r for r in group if r["month"][5:] in {"03", "06", "09", "12"}]
        gap = "fixed_flows_endpoint_gap"
        summaries[fiscal_year] = {
            "latest_month": group[-1]["month"],
            "latest_completed_quarter_end": quarter_end[-1]["month"],
            "max_endpoint_gap_all_observed_months": max(r[gap] for r in group),
            "max_endpoint_gap_completed_quarter_ends_only": max(r[gap] for r in quarter_end),
            "max_endpoint_gap_months_through_same_quarter_end": max(
                r[gap] for r in group if r["month"] <= quarter_end[-1]["month"]
            ),
            "months_ending_with_positive_temporary_debt": [r["month"] for r in group if r["end_debt"] > 0],
        }
    original, revised = raw["2026-07"], raw["2026-07-revised"]
    return {
        "unit": "USD thousands",
        "scope": "California General Fund funded cash; July 2025 through October 2026",
        "rows": rows,
        "fiscal_windows": summaries,
        "july_2026_revision_change_revised_minus_original": {
            key: revised[key] - original[key] for key in
            ("receipts", "disbursements", "end_cash", "end_debt", "unused_borrowable")
        },
    }


def main():
    raw = json.loads((HERE / "observations.json").read_text())
    print(json.dumps(report(raw), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
