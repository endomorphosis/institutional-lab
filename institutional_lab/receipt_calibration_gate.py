"""Conservative descriptor check for receipt and administrative endpoints.

This is not a calibration, transport, or causal-inference interface.
The caller is responsible for a truthful, independently reviewed descriptor.
"""

from collections.abc import Mapping
from dataclasses import dataclass
import re


FIELDS = ("setting", "cohort", "unit", "endpoint", "statistic", "weighting",
          "clock", "followup", "comparison")
EVIDENCE_KINDS = frozenset({"published_aggregate", "conditional_bound", "synthetic"})
CLOCK_KEYS = {
    "fixed_days": frozenset({"kind", "origin", "days", "boundary"}),
    "individual_interview": frozenset({"kind", "event"}),
    "elapsed_days": frozenset({"kind", "origin", "end_event"}),
    "coded_endpoint": frozenset({"kind", "protocol"}),
}
STATISTICS = frozenset({"indicator_share", "mean_duration_days",
                        "mean_abs_deviation_from_weekly_local_median_days",
                        "assignment_contrast_pp"})
WEIGHTING = frozenset({"unit_count", "official_payment_amount", "design_weighted",
                       "paid_invoice_value"})
IDENTIFIER = re.compile(r"[a-z][a-z0-9_]*", re.ASCII)


def _token(value):
    return type(value) is str and IDENTIFIER.fullmatch(value) is not None


def _validate_clock(clock):
    if not isinstance(clock, Mapping):
        raise ValueError("clock must be a mapping or null")
    kind = clock.get("kind")
    if type(kind) is not str or kind not in CLOCK_KEYS or set(clock) != CLOCK_KEYS[kind]:
        raise ValueError("unrecognized clock kind or malformed clock fields")
    if kind == "fixed_days":
        if type(clock["days"]) is not int or clock["days"] < 0:
            raise ValueError("fixed clock days must be a nonnegative integer")
        if type(clock["boundary"]) is not str or clock["boundary"] not in ("inclusive", "strict"):
            raise ValueError("fixed clock requires explicit strict or inclusive boundary")
    if not all(_token(value) for name, value in clock.items() if name != "days"):
        raise ValueError("clock tokens must be explicit canonical identifiers")
    return dict(clock)


def _normalize(descriptor):
    if not isinstance(descriptor, Mapping) or set(descriptor) != set(FIELDS):
        raise ValueError("descriptor must contain exactly the required receipt fields")
    normalized = {}
    for field in FIELDS:
        value = descriptor[field]
        if value is not None:
            if field == "clock":
                value = _validate_clock(value)
            elif not _token(value):
                raise ValueError(f"{field} must be a canonical identifier or null")
            elif field == "statistic" and value not in STATISTICS:
                raise ValueError("unsupported statistic")
            elif field == "weighting" and value not in WEIGHTING:
                raise ValueError("unsupported weighting")
        normalized[field] = value
    return normalized


@dataclass(frozen=True)
class Finding:
    field: str
    issue: str


@dataclass(frozen=True)
class Compatibility:
    status: str
    findings: tuple[Finding, ...]

    @property
    def calibration_authorized(self):
        return False


def compare_descriptors(source: Mapping, target: Mapping, *, evidence_kind: str) -> Compatibility:
    """Compare exact identities; null is unknown, even against another null.

    A descriptive match is permission to compare the explicitly declared
    summary only. Evidence kind is a reviewed input, not a result of this
    function. Use the accompanying pinned assay for worked evidence examples.
    """
    if type(evidence_kind) is not str or evidence_kind not in EVIDENCE_KINDS:
        raise ValueError("unsupported evidence kind")
    left, right = _normalize(source), _normalize(target)
    findings = []
    for field in FIELDS:
        a, b = left[field], right[field]
        if a is None or b is None:
            findings.append(Finding(field, "unknown_both" if a is b else
                                    "unknown_source" if a is None else "unknown_target"))
        elif a != b:
            findings.append(Finding(field, "mismatch"))
    metadata_problem = bool(findings)
    if evidence_kind != "published_aggregate":
        findings.append(Finding("evidence_kind", "not_published_observation"))
    status = ("not_comparable" if metadata_problem else
              "not_published_observation" if findings else "descriptive_match_only")
    return Compatibility(status, tuple(findings))
