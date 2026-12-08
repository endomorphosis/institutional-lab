"""Replay Run494's nine fixed comparisons from hash-pinned prior audits."""

from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path

from institutional_lab.receipt_calibration_gate import compare_descriptors


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
PARENTS = ("counsel_possession", "smartcard_paid_yet_weights", "smartcard_payment_deadline")
AUDITS = {"housing": PARENTS[0], "interview": PARENTS[1], "moments": PARENTS[2]}


def verify_pins():
    expected = {f"validation/{name}/{file}.json" for name in PARENTS
                for file in ("source", "report")}
    checked = {}
    for line in (HERE / "source-pins.sha256").read_text().splitlines():
        digest, path = line.split()
        if path not in expected or path in checked:
            raise ValueError("unrecognized or duplicate prior audit path")
        if sha256((ROOT / path).read_bytes()).hexdigest() != digest:
            raise ValueError(f"prior audit content changed: {path}")
        checked[path] = digest
    if set(checked) != expected:
        raise ValueError("incomplete prior audit pins")
    return checked


def comparisons():
    pins = verify_pins()

    def load(name):
        return json.loads((ROOT / "validation" / AUDITS[name] / "source.json").read_bytes())

    housing, interview, moments = (load(n) for n in ("housing", "interview", "moments"))
    core = dict(setting="smartcards_nregs_study",
                cohort="all_owed_work_weeks", unit="individual_week",
                endpoint="reported_payment_receipt", statistic="indicator_share",
                weighting="unit_count", followup="complete_through_requested_day",
                comparison="descriptive_control_arm")
    fixed = dict(core, clock=dict(kind="fixed_days", origin=moments["lag_start"],
                                  days=moments["deadline_inclusive_days"], boundary="inclusive"))
    paid = dict(core, cohort="included_paid_status_estimation_weeks",
                weighting=interview["weight"],
                clock=dict(kind="individual_interview", event="survey_interview"), followup=None)
    delay = dict(core, cohort="included_payment_lag_estimation_weeks",
                 statistic="mean_duration_days", weighting=None, followup=None,
                 clock=dict(kind="elapsed_days", origin=moments["lag_start"],
                            end_event=moments["lag_end"]))
    deviation = dict(delay, statistic="mean_abs_deviation_from_weekly_local_median_days")
    if (interview["program"], moments["panel"], interview["unit"], moments["unit"]) != (
            "NREGS", "NREGS", "individual-week", "individual-week"):
        raise ValueError("archived endpoint definition changed")

    rows = {r["id"]: r for r in housing["rows"]}

    def housing_descriptor(row):
        if row["site"] != "housing" or row["weight"] != "unweighted":
            raise ValueError("wrong site or weight for published replay")
        endpoint = {"actual": "coded_evictor_actual_possession", "judgment": "evictor_judgment"}
        return dict(setting="massachusetts_housing_court_counsel_offer_trial", cohort=row["scope"],
                    unit="published_study_case", endpoint=endpoint[row["endpoint"]],
                    statistic="assignment_contrast_pp", weighting="unit_count",
                    clock=dict(kind="coded_endpoint", protocol="study_end_of_dispute_coding"),
                    # This explicitly limits the comparison to reported outcome coding.
                    # It does not assert complete fixed-horizon follow-up for trial cases.
                    followup="published_outcome_coding_only",
                    comparison="assigned_full_counsel_offer_vs_assigned_control")

    actual, judgment, broad = (rows[k] for k in ("housing_complaint_actual", "housing_judgment",
                                                 "housing_all_actual"))
    actual_descriptor = housing_descriptor(actual)
    bound_descriptor = dict(paid, weighting="unit_count", cohort="stipulated_positive_weight_rows",
                            followup="stipulated_complete_by_interview")
    incomplete = dict(actual_descriptor, followup=None)
    observations = []
    for id_, source, target, kind, prior, display in [
        ("interview_to_day14", paid, fixed, "published_aggregate", "interview",
         dict(control_centers=interview["control_mean"], locator="Table E.2, cols 3 to 6")),
        ("mean_lag_to_day14", delay, fixed, "published_aggregate", "moments",
         dict(control_centers=moments["control_mean"][:2], locator="Table 2, cols 5 and 6")),
        ("deviation_to_day14", deviation, fixed, "published_aggregate", "moments",
         dict(control_centers=moments["control_mean"][2:], locator="Table 2, cols 7 and 8")),
        ("housing_judgment_to_actual", housing_descriptor(judgment), actual_descriptor,
         "published_aggregate", "housing", judgment),
        ("housing_broad_to_complaint", housing_descriptor(broad), actual_descriptor,
         "published_aggregate", "housing", broad),
        ("housing_exact_published_descriptor", actual_descriptor, actual_descriptor,
         "published_aggregate", "housing", actual),
        ("conditional_bound_mirror", bound_descriptor, bound_descriptor,
         "conditional_bound", "interview", None),
        ("synthetic_deadline_control", fixed, fixed, "synthetic", None, None),
        ("unresolved_followup_mirror", incomplete, incomplete, "published_aggregate", "housing", None),
    ]:
        assessed = compare_descriptors(source, target, evidence_kind=kind)
        observations.append(dict(id=id_, source=source, target=target, evidence_kind=kind,
                                 prior_audit=AUDITS.get(prior), publication_display=display,
                                 status=assessed.status, findings=[asdict(f) for f in assessed.findings],
                                 calibration_authorized=assessed.calibration_authorized))
    return dict(schema=1, locked_comparisons=9, prior_audit_pins=pins,
                calibration_performed=False, simulation_run=False, comparisons=observations)


if __name__ == "__main__":
    print(json.dumps(comparisons(), indent=2, sort_keys=True))
