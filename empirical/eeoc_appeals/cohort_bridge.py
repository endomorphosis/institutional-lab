"""Replay frozen EEOC appeal margins without joining competing report vintages."""
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


SOURCE = Path(__file__).with_name("source.json")


def rate(count, population):
    if not population:
        return None
    q = Fraction(count, population)
    return [q.numerator, q.denominator]


def cohort_snapshot(opening, filed, pending, older_pending):
    """Two-cohort arithmetic conditional on an aligned, closed accounting frame."""
    counts = (opening, filed, pending, older_pending)
    if any(type(n) is not int or n < 0 for n in counts):
        raise ValueError("Expected nonnegative integer counts")
    if not (0 <= older_pending <= min(opening, pending)
            and pending - older_pending <= filed):
        raise ValueError("Pending stock is not a feasible partition")
    recent_pending = pending - older_pending
    prior_absent, recent_absent = opening - older_pending, filed - recent_pending
    # If the age split were hidden, any of these endpoints can be attained
    # while preserving both opening margins and aggregate closing stock.
    lower, upper = max(0, filed - pending), min(filed, opening + filed - pending)
    return dict(prior_pending=older_pending, current_pending=recent_pending,
                prior_absent=prior_absent, current_absent=recent_absent,
                prior_not_pending_share=rate(prior_absent, opening),
                current_not_pending_share=rate(recent_absent, filed),
                pooled_not_pending_share=rate(prior_absent + recent_absent, opening + filed),
                current_share_of_implied_outflow=rate(recent_absent, prior_absent + recent_absent),
                current_absent_bounds_without_split=[lower, upper],
                current_not_pending_share_bounds_without_split=[rate(lower, filed), rate(upper, filed)])


def evaluate(source):
    no_fear = source["no_fear"]["rows"]
    cbj = source["cbj"]["rows"]
    if [row["year"] for row in no_fear] != [2022, 2023, 2024, 2025] or [
            row["year"] for row in cbj] != [2023, 2024, 2025]:
        raise ValueError("Expected pinned and aligned actual fiscal-year columns")
    results = []
    for previous, current, budget in zip(no_fear[:-1], no_fear[1:], cbj, strict=True):
        opening, filed, closing = previous["pending"], current["filed"], current["pending"]
        cohorts = cohort_snapshot(opening, filed, closing, current["earlier_filing_row"])
        source_out = opening + filed - closing
        totals = {key: budget[key] for key in ("opening", "receipts", "workload", "resolutions", "closing")}
        if any(type(n) is not int or n < 0 for n in totals.values()):
            raise ValueError("Invalid budget workload count")
        adjustment = budget["workload"] - budget["opening"] - budget["receipts"]
        line_residual = budget["closing"] - budget["workload"] + budget["resolutions"]
        differences = dict(opening=opening - budget["opening"], filed=filed - budget["receipts"],
                           closing=closing - budget["closing"])
        if (source_out - budget["resolutions"] != differences["opening"] + differences["filed"]
                - differences["closing"] - adjustment - line_residual):
            raise ArithmeticError("Source bridge did not reconcile")
        results.append(dict(year=current["year"], no_fear_opening_proxy=opening, no_fear_filed=filed,
                            no_fear_closing=closing, no_fear_implied_outflow=source_out,
                            no_fear_reported_mean_days=current["all_appeals_mean_days"],
                            no_fear_earlier_row_scope=("literal_and_heading_agree" if current["year"] == 2025
                                                       else "heading_interpretation_only"),
                            conditional_no_fear_cohorts=cohorts, cbj=totals,
                            cbj_workload_minus_opening_and_receipts=adjustment,
                            cbj_closing_minus_unresolved_workload=line_residual,
                            no_fear_minus_cbj_common_margins=differences,
                            no_fear_implied_outflow_minus_cbj_resolutions=source_out - budget["resolutions"],
                            cbj_resolutions_per_receipt_not_a_probability=rate(
                                budget["resolutions"], budget["receipts"])))
    return results


def report():
    raw = SOURCE.read_bytes()
    source = json.loads(raw)
    return dict(schema="institutional-lab/eeoc-appeals-cohort-bridge/v1",
                source_sha256=sha256(raw).hexdigest(),
                sources={k: source[k]["url"] for k in ("no_fear", "cbj")},
                rates="Exact rational [numerator, denominator]; null if no denominator.",
                interpretation=[
                    "No FEAR cohort columns assume comparable year-end inventories, "
                    "a common frame across years, and no other flows or revisions.",
                    "Pre-FY 2025 is the literal older-filing label across the source columns; "
                    "FY 2023–24 splits are year-relative sensitivity only.",
                    "No FEAR and the budget table are different reports; gaps are not linked cases.",
                ],
                scope="Administrative margins and conditional end-of-fiscal-year stock accounting. "
                      "No linked case histories, fixed-duration conclusion, payment, or regime effect.",
                rows=evaluate(source))


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
