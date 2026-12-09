"""Reproduce the cohort bridge without equating service and discipline."""

from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

from institutional_lab.charge_enforcement_coverage import ChargeFrame, Dispositions
from institutional_lab.receipt_calibration_gate import compare_descriptors

HERE = Path(__file__).resolve().parent


def read_source():
    raw = (HERE / "source.json").read_bytes()
    out = json.loads(raw)
    if out["schema"] != 1 or out["unit"] != "serious_charge_recommendation_case":
        raise ValueError("not the frozen serious recommendation frame")
    return out, sha256(raw).hexdigest()


def group(source):
    def cases(key):
        rows = source[key]
        if len({k for k, _ in rows}) != len(rows) or any(type(n) is not int or n < 0 for _, n in rows):
            raise ValueError("noncanonical source subgroup")
        return sum(n for _, n in rows)
    return Dispositions(cases("discipline"), cases("no_discipline"), cases("pending"))


def record(d):
    return dict(**asdict(d), total=d.total, resolved=d.resolved,
                confirmed_share=str(d.confirmed_share),
                resolved_share=None if d.resolved_share is None else str(d.resolved_share),
                conditional_eventual_bounds=[str(x) for x in d.eventual_bounds])


def report():
    source, digest = read_source()
    frame = ChargeFrame(group(source["served"]), group(source["internally_retained_without_service"]),
                        source["service_status_missing"])
    if (frame.served.total, frame.retained_unserved.total, frame.known_service, frame.whole_frame.total) != (
            source["served_total"], source["internally_retained_without_service_total"],
            source["service_status_known"], source["recommended"]):
        raise ValueError("source counts do not reconcile")

    flags = dict(setting="nyc_comptroller_ccrb_charges_audit",
                 cohort="all_serious_charge_recommendation_cases", unit="recommendation_case",
                 endpoint="confirmed_discipline_recorded_in_audit", statistic="indicator_share",
                 weighting="unit_count", clock=dict(kind="coded_endpoint", protocol="published_tables_10_11"),
                 followup="reported_disposition_snapshot_with_unresolved",
                 comparison="serious_recommendations_descriptive_counts")
    served = dict(flags, cohort="known_charge_service_status",
                  endpoint="charges_served_recorded_in_audit")
    closed = dict(flags, cohort="served_cases_with_resolved_disposition", followup="resolved_only")
    fixed = dict(flags, endpoint="discipline_implemented_within_deadline",
                 clock=dict(kind="fixed_days", origin="recommendation", days=90, boundary="inclusive"),
                 followup="complete_followup_through_day_90")
    checks = {}
    for key, left, right, evidence in (
        ("service_is_not_discipline", served, flags, "published_aggregate"),
        ("resolved_is_not_full_frame", closed, flags, "published_aggregate"),
        ("audit_snapshot_is_not_fixed_horizon", flags, fixed, "published_aggregate"),
        ("reported_flags_match_their_own_description", flags, flags, "published_aggregate"),
        ("bounds_are_not_observations", flags, flags, "conditional_bound"),
    ):
        result = compare_descriptors(left, right, evidence_kind=evidence)
        checks[key] = dict(**asdict(result), calibration_authorized=result.calibration_authorized)
    return dict(schema=1, source_sha256=digest, frame_label=source["unit"],
                known_service=frame.known_service,
                service_recorded_among_known=str(frame.known_service_share),
                service_bounds_on_full_frame=[str(x) for x in frame.service_bounds],
                missing_service_and_outcome=frame.missing,
                all_recommendations=record(frame.whole_frame),
                served=record(frame.served), retained_unserved=record(frame.retained_unserved),
                known_route_resolved_gap=str(frame.served.resolved_share - frame.retained_unserved.resolved_share),
                known_route_eventual_gap_bounds=[str(x) for x in frame.known_route_gap_bounds],
                flags_are_reported_dispositions_not_penalty_delivery=True,
                compatibility=checks, is_simulation=False, is_causal=False)


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
