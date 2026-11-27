"""Audit published FY2026 reciprocal library borrowing counts and awards."""

import csv
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = "https://libguides.ctstatelibrary.org/ld.php?content_id=72702154"
EXTRACT_SHA256 = "783512ab42685a9f5c0a68b069ce04dec0505b563de20c680749de709c70cea8"
POOL = 35_181_900  # cents, the PDF header for each pool
PUBLISHED_LENT = 2_626_241
PUBLISHED_BORROWED = 2_657_476


def load():
    path = ROOT / "fy2026.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != EXTRACT_SHA256:
        raise ValueError("borrowIT source projection differs from pinned transcription")
    with path.open(encoding="utf-8", newline="") as stream:
        return tuple({k: v if k == "town_library" else int(v) for k, v in row.items()}
                     for row in csv.DictReader(stream))


def rounded_cent(exact_cents):
    if exact_cents < 0:
        raise ValueError("nonnegative amounts only")
    return int(exact_cents+F(1, 2))


def report():
    rows = load()
    def total(key):
        return sum(r[key] for r in rows)
    lent, borrowed = total("lent"), total("borrowed")
    if (lent, borrowed) != (PUBLISHED_LENT, PUBLISHED_BORROWED):
        raise ValueError("loan count totals differ from printed header")
    mismatch = [r for r in rows if r["lent"]-r["borrowed"] != r["net_loans"]]
    if len(mismatch) != 1:
        raise ValueError("the fixed sensitivity assumes one named disagreement")
    odd = mismatch[0]
    repaired = [r["borrowed"]+r["net_loans"] if r is odd else r["lent"] for r in rows]
    n_positive = sum(max(0, r["net_loans"]) for r in rows)
    positive = [i for i, r in enumerate(rows) if r["net_loans"] > 0]
    expected_base_raw = [rounded_cent(F(POOL*r["lent"], lent)) for r in rows]
    expected_base_sensitivity = [rounded_cent(F(POOL*l, sum(repaired))) for l in repaired]
    expected_bonus = [rounded_cent(F(POOL*max(0, r["net_loans"]), n_positive)) for r in rows]
    total_whole = total("expected_whole_dollars")
    gross_only_shares = [F(l, sum(repaired)) for l in repaired]
    top_published = sorted(rows, key=lambda r: r["expected_whole_dollars"], reverse=True)[:5]
    return {
        "scope": "Expected award schedule and a one-row reconciliation sensitivity; not verified cash or costs.",
        "source": SOURCE,
        "source_projection_sha256": EXTRACT_SHA256,
        "rows": len(rows),
        "printed_and_summed_counts": {"lent": lent, "borrowed": borrowed},
        "reported_borrowed_minus_reported_lent": borrowed-lent,
        "sum_of_printed_net_loan_rows": total("net_loans"),
        "net_lending_mismatch": odd,
        "bonus_eligible_rows": len(positive),
        "sum_positive_net_loans": n_positive,
        "award_ledger": {
            "pool_cents_each": POOL,
            "sum_base_row_cents": total("base_cents"),
            "sum_bonus_row_cents": total("bonus_cents"),
            "sum_expected_whole_dollars": total_whole,
            "raw_gross_formula_nonmatching_rows":
                sum(a != r["base_cents"] for a, r in zip(expected_base_raw, rows)),
            "bonus_formula_matching_rows":
                sum(a == r["bonus_cents"] for a, r in zip(expected_bonus, rows)),
            "gross_formula_matching_rows_under_sensitivity":
                sum(a == r["base_cents"] for a, r in zip(expected_base_sensitivity, rows)),
        },
        "one_row_gross_count_sensitivity": {
            "adjusted_lent_for_mismatching_row": odd["borrowed"]+odd["net_loans"],
            "adjusted_gross_loans": sum(repaired),
            "borrowed_minus_adjusted_gross": borrowed-sum(repaired),
            "base_dollars_per_gross_loan": F(POOL, 100*sum(repaired)),
            "bonus_dollars_per_positive_net_loan": F(POOL, 100*n_positive),
        },
        "fixed_budget_comparison": {
            "gross_only_descriptive_top5_share_under_sensitivity": sum(sorted(gross_only_shares)[-5:]),
            "published_top5_share": F(sum(r["expected_whole_dollars"] for r in top_published), total_whole),
            "published_top5": [r["town_library"] for r in top_published],
            "gross_only_share_for_positive_net_rows_under_sensitivity": sum(gross_only_shares[i] for i in positive),
            "published_share_for_positive_net_rows":
                F(sum(rows[i]["expected_whole_dollars"] for i in positive), total_whole),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
