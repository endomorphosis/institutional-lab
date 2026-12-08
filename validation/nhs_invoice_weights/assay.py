"""Replay Run496 using the frozen Sherwood Forest Hospitals aggregate only."""
from dataclasses import asdict
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from institutional_lab.paid_invoice_weights import PaidInvoices
from institutional_lab.receipt_calibration_gate import compare_descriptors

HERE = Path(__file__).resolve().parent
NUMERIC_FIELDS = ("paid_count", "timely_count", "paid_value", "timely_value")
KEYS = (("fy2024_25", "non_nhs"), ("fy2024_25", "nhs"),
        ("fy2025_26", "non_nhs"), ("fy2025_26", "nhs"))


def load_source():
    path = HERE / "source.json"
    raw = path.read_bytes()
    source = json.loads(raw)
    if source["schema"] != 1 or tuple((r["period"], r["type"]) for r in source["rows"]) != KEYS:
        raise ValueError("unexpected source frame")
    return source, sha256(raw).hexdigest()


def measure(row):
    return PaidInvoices(**{field: row[field] for field in NUMERIC_FIELDS})


def summarize():
    source, source_sha = load_source()
    rows, values = [], {}
    for row in source["rows"]:
        observed = measure(row)
        values[row["period"], row["type"]] = observed
        count, value = observed.count_share, observed.value_share
        for num, shown in zip((count, value), row["display_pct"], strict=True):
            if abs(100 * num - shown) > Fraction(1, 2):
                raise ValueError("printed percentage does not match the reported aggregate")
        rows.append(dict(period=row["period"], counterparty=row["type"], **asdict(observed),
                         late_count=observed.late_count, late_value=observed.late_value,
                         count_share=str(count), value_share=str(value),
                         value_minus_count_pp=str(100 * observed.weight_gap),
                         timely_mean_reported_thousand_pounds=str(observed.timely_mean),
                         late_mean_reported_thousand_pounds=str(observed.late_mean),
                         timely_to_late_mean_ratio=(str(observed.timely_mean / observed.late_mean)
                                                    if observed.timely_mean is not None
                                                    and observed.late_mean else None),
                         sign_certificate=observed.sign_certificate))
    changes = {}
    for kind in ("nhs", "non_nhs"):
        before, after = (values[p, kind] for p in ("fy2024_25", "fy2025_26"))
        changes[kind] = dict(count_pp=str(100 * (after.count_share - before.count_share)),
                             value_pp=str(100 * (after.value_share - before.value_share)))

    # No transport, extra authorization, or fit is inferred from exact metadata.
    count = dict(setting=source["trust"], cohort=source["unit"], unit="trade_invoice",
                 endpoint="paid_within_reported_target", statistic="indicator_share",
                 weighting="unit_count", clock=dict(kind="coded_endpoint", protocol=source["clock"]),
                 followup="paid_in_year_denominator_only", comparison="fy2025_26_non_nhs_descriptive")
    value = dict(count, weighting="paid_invoice_value")
    all_owed = dict(count, cohort="all_valid_owed_invoices", followup="complete_followup_through_due_date")
    fixed30 = dict(count, clock=dict(kind="fixed_days", origin="invoice_received",
                                   days=30, boundary="inclusive"))
    checks = {}
    for name, a, b in (("amount_vs_count", value, count), ("count_vs_itself", count, count),
                       ("paid_vs_all_owed", count, all_owed), ("terms_vs_fixed_30_days", count, fixed30)):
        finding = compare_descriptors(a, b, evidence_kind="published_aggregate")
        checks[name] = {**asdict(finding), "calibration_authorized": finding.calibration_authorized}
    return dict(schema=1, source_sha256=source_sha, paid_scope=source["unit"],
                amount_unit=source["amount_unit"], rows=rows, year_changes_pp=changes,
                compatibility=checks, is_simulation=False, is_causal=False)


if __name__ == "__main__":
    print(json.dumps(summarize(), indent=2, sort_keys=True))
