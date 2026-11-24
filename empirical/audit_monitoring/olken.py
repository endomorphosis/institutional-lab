"""Published endpoint benchmark and exact interior sensitivity; no microdata fit."""

import json
from dataclasses import asdict, dataclass
from fractions import Fraction as Q


@dataclass(frozen=True)
class RoadRow:
    n: int
    control_mean: str
    audit_mean: str
    no_fe_effect_se_p: tuple[str, str, str]
    engineer_fe_effect_se_p: tuple[str, str, str]
    stratum_fe_effect_se_p: tuple[str, str, str]

    @property
    def raw_reduction(self) -> Q:
        return Q(self.control_mean) - Q(self.audit_mean)


TABLE_4 = {
    "road_major_items": RoadRow(
        477, ".277", ".192", ("-.085", ".044", ".058"),
        ("-.076", ".036", ".039"), ("-.048", ".031", ".123"),
    ),
    "road_and_ancillary_major_items": RoadRow(
        538, ".291", ".199", ("-.091", ".043", ".034"),
        ("-.086", ".037", ".022"), ("-.090", ".034", ".008"),
    ),
}
# Household paid-work probability interactions, not spending losses.
TABLE_8 = {
    "n_households": 3386,
    "audit_x_village_official_family_col1_coef_se": (".079", ".034"),
    "audit_x_project_head_family_col2_coef_se": (".138", ".060"),
}
# This denominator is the phase-II *audited* villages only.
TABLE_7 = {"n_phase_ii_villages": 283, "any_finding_share_rounded": ".90"}
BASELINE = Q(4, 100)
NEAR_CERTAIN = Q(1)  # Published endpoint description, not a measured propensity.


@dataclass(frozen=True)
class ReductionBounds:
    low: Q
    high: Q


def reduction_bounds(
    audit_rate: Q,
    total_reduction: Q,
    *,
    low_rate: Q = BASELINE,
    high_rate: Q = NEAR_CERTAIN,
    shape: str = "monotone",
) -> ReductionBounds:
    """Sharp pointwise reduction bounds conditional on fixed endpoints.

    Uses a nonnegative monotone reduction, optionally concave (diminishing
    returns) or convex (increasing returns). Endpoint values are exact
    supplied inputs, not confidence bounds. Each bound is attained by
    joining the two anchors to the midpoint bound with straight segments.
    """
    values = (audit_rate, total_reduction, low_rate, high_rate)
    if any(type(v) not in (Q, int) for v in values):
        raise TypeError("use integers or fractions for exact arithmetic")
    audit_rate, total_reduction, low_rate, high_rate = map(Q, values)
    if not 0 <= low_rate < high_rate <= 1 or not low_rate <= audit_rate <= high_rate:
        raise ValueError("rate must lie between distinct probability endpoints")
    if total_reduction < 0:
        raise ValueError("monotone reduction requires a nonnegative endpoint reduction")
    if shape not in {"monotone", "concave", "convex", "linear"}:
        raise ValueError("unknown response shape")
    chord = (audit_rate - low_rate) * total_reduction / (high_rate - low_rate)
    if audit_rate in (low_rate, high_rate) or shape == "linear":
        return ReductionBounds(chord, chord)
    lo = chord if shape == "concave" else Q(0)
    hi = chord if shape == "convex" else total_reduction
    return ReductionBounds(lo, hi)


def report() -> dict:
    rates = (Q(1, 4), Q(1, 2))
    return {
        "scope": "published aggregate benchmark, not sanction calibration or microdata replication",
        "source": "https://doi.org/10.1086/517935",
        "outcome_scale": "log(reported expenditure) minus log(estimated actual expenditure)",
        "audit_rate_anchors": (str(BASELINE), str(NEAR_CERTAIN)),
        "table_4": {name: asdict(row) for name, row in TABLE_4.items()},
        "table_7": TABLE_7,
        "table_8": TABLE_8,
        "shape_bounds_on_reduction_from_descriptive_means": {
            name: {
                str(rate): {
                    shape: asdict(reduction_bounds(rate, row.raw_reduction, shape=shape))
                    for shape in ("monotone", "concave", "convex", "linear")
                }
                for rate in rates
            }
            for name, row in TABLE_4.items()
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, sort_keys=True, indent=2))
