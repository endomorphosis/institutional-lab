"""Replay the California State Auditor's nested HCV counts, with exact arithmetic."""
from dataclasses import asdict, dataclass
from fractions import Fraction
import json

AUDIT = "https://www.auditor.ca.gov/reports/2024-104/"
TABLE_ROOT = "https://www.auditor.ca.gov/wp-content/uploads/2026/03/2024-104-WP-table-"
SOURCE = {
    "figure_9": AUDIT,
    "orange_placement_table_A5": TABLE_ROOT + "A5.pdf",
    "riverside_placement_table_B1": TABLE_ROOT + "B1.pdf",
    "stage_timing_table_6": TABLE_ROOT + "6.pdf",
}


@dataclass(frozen=True)
class Funnel:
    evaluated: int
    approved: int
    housed: int

    def __post_init__(self):
        if not 0 <= self.housed <= self.approved <= self.evaluated or self.evaluated <= 0:
            raise ValueError("require positive evaluated and nested outcome counts")

    @property
    def approval(self):
        return Fraction(self.approved, self.evaluated)

    @property
    def placement_given_approval(self):
        # Conditional probability is undefined when no vouchers were approved.
        return Fraction(self.housed, self.approved) if self.approved else None

    @property
    def placement(self):
        return Fraction(self.housed, self.evaluated)


ORANGE = Funnel(1491, 999, 721)
RIVERSIDE = Funnel(15487, 2125, 1532)
COMMON_PLACEMENT = Fraction(18, 25)


def describe(funnel):
    conditional = funnel.placement_given_approval
    return {
        "counts": asdict(funnel),
        "not_approved": funnel.evaluated - funnel.approved,
        "approved_not_observed_housed": funnel.approved - funnel.housed,
        "approved_per_evaluated": str(funnel.approval),
        "housed_per_approved": str(conditional) if conditional is not None else None,
        "housed_per_evaluated": str(funnel.placement),
        "housed_per_evaluated_at_common_72pct_downstream": str(
            funnel.approval * COMMON_PLACEMENT
        ),
    }


def decompose(high, low):
    """Both substitution orders and their mean; no causal interpretation."""
    a, b = high.approval, low.approval
    q, s = high.placement_given_approval, low.placement_given_approval
    if q is None or s is None:
        raise ValueError("decomposition requires positive approvals in both cohorts")
    approval_first = ((a - b) * s, a * (q - s))
    placement_first = ((a - b) * q, b * (q - s))
    symmetric = tuple((x + y) / 2 for x, y in zip(approval_first, placement_first))
    parts = (approval_first, placement_first, symmetric)
    keys = ("approval_first", "placement_first", "symmetric")
    return {
        key: {"approval": str(x), "placement_given_approval": str(y)}
        for key, (x, y) in zip(keys, parts)
    }


def report():
    return {
        "scope": {
            "source": "California State Auditor Report 2024-104, published 2026-03-19",
            "sources": SOURCE,
            "cohort": "HCV applications evaluated after waitlist selection during 2022–2024",
            "placement_observation_end": "2024-12-31",
            "data_reliability": "undetermined for application and outcome statistics",
            "sacramento": "excluded; evaluation outcomes not consistently recorded",
            "interpretation": "descriptive, not a causal estimate or a waitlist-entry success rate",
        },
        "cohorts": {"orange": describe(ORANGE), "riverside": describe(RIVERSIDE)},
        "conditional_placement_assumed_in_common_rate_sensitivity": str(COMMON_PLACEMENT),
        "orange_minus_riverside": {
            "housed_per_evaluated": str(ORANGE.placement - RIVERSIDE.placement),
            "housed_per_approved": str(
                ORANGE.placement_given_approval - RIVERSIDE.placement_given_approval
            ),
            "exact_gap_decomposition": decompose(ORANGE, RIVERSIDE),
        },
        "fixed_riverside_approval_sensitivity": {
            "max_housed_per_evaluated_at_perfect_placement": str(RIVERSIDE.approval),
            "remaining_gap_to_orange_at_perfect_placement": str(
                ORANGE.placement - RIVERSIDE.approval
            ),
        },
        "separate_stage_timing_not_end_to_end": {
            "orange": {"evaluate_mean_days": 219, "evaluate_median_days": 185,
                       "obtain_housing_mean_days": 88, "obtain_housing_median_days": 67},
            "riverside": {"evaluate_mean_days": 94, "evaluate_median_days": 92,
                          "obtain_housing_mean_days": 160, "obtain_housing_median_days": 58},
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2, ensure_ascii=False))
