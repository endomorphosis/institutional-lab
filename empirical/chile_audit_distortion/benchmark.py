"""Audit cutoff contrasts and a weak-IV sensitivity envelope from printed cells."""

from fractions import Fraction as F
import json
from pathlib import Path


CELLS = Path(__file__).with_name("cells.json")
Z = F("1.96")
Z_BONFERRONI_TWO = F("2.242")  # upward rounded two-sided 95% family-wise cutoff
RD = ("audit_T3", "auction_T4A", "direct_T4B")


def linear_envelope(terms, z=Z):
    """Unknown-covariance normal envelope for one linear contrast."""
    terms = tuple(terms)
    center = sum(weight * estimate for weight, estimate, _ in terms)
    half = z * sum(abs(weight) * se for weight, _, se in terms)
    return center - half, center + half


def ratio_envelope(first, reduced, z=Z):
    """Invert |Y-bX| <= z*(sY+|b|*sX) when X-z*sX is positive.

    Return None rather than claiming a bounded interval outside that domain.
    The corners come from the support of the box, not joint box coverage.
    """
    x, sx = first
    y, sy = reduced
    values_x = (x - z * sx, x + z * sx)
    if values_x[0] <= 0:
        return None
    corners = [yy / xx for xx in values_x for yy in (y - z * sy, y + z * sy)]
    return min(corners), max(corners)


def summarize(spec):
    first, auction, direct = (tuple(map(F, spec[k])) for k in RD)
    x, sx = first
    endpoints = {k: linear_envelope([(1, *pair)]) for k, pair in zip(RD, (first, auction, direct))}
    two = [linear_envelope([(1, *pair)], Z_BONFERRONI_TWO) for pair in (auction, direct)]
    shift = linear_envelope([(-1, *auction), (1, *direct)])
    combined = linear_envelope([(1, *auction), (1, *direct)])
    return {
        "first_stage_squared_z": str((x / sx) ** 2),
        "individual_95_normal_envelopes": {k: list(map(str, v)) for k, v in endpoints.items()},
        "direct_minus_auction": {
            "estimate": str(direct[0] - auction[0]), "95_envelope": list(map(str, shift)),
        },
        "direct_plus_auction": {
            "estimate": str(direct[0] + auction[0]), "95_envelope": list(map(str, combined)),
        },
        "bonferroni_95_both_expected_signs": two[0][1] < 0 < two[1][0],
        "ratio_sensitivity": {
            k: {
                "raw_wald_point": str(pair[0] / x),
                "unknown_covariance_normal_inversion": (
                    [str(t) for t in bound]
                    if (bound := ratio_envelope(first, pair)) is not None else None
                ),
            }
            for k, pair in (("auction", auction), ("direct", direct))
        },
    }


def report():
    data = json.loads(CELLS.read_text())
    panels = data["additional_audits_TA12"]
    unadjusted = [F(v) for v in panels["A"]["direct_mean"]]
    added_a = [F(b) for b, _ in panels["A"]["auction_minus_direct"]]
    added_b = [F(b) for b, _ in panels["B"]["auction_minus_direct"]]
    return {
        "paper_doi": data["paper_doi"],
        "paper_pdf_sha256": data["paper_pdf_sha256"],
        "z_individual": str(Z),
        "z_two_contrasts_bonferroni": str(Z_BONFERRONI_TWO),
        "rd_columns": {key: summarize(spec) for key, spec in data["rd_columns"].items()},
        "additional_audits_descriptive_only": {
            "unadjusted_checks_per_auction_vs_direct_ratio": str((unadjusted[0] + added_a[0]) / unadjusted[0]),
            "unadjusted_detected_infractions_per_auction_vs_direct_ratio": str((unadjusted[3] + added_a[3]) / unadjusted[3]),
            "adjusted_check_gap_fraction_in_award_stage": str(added_b[1] / added_b[0]),
            "adjusted_infraction_gap_fraction_in_award_stage": str(added_b[4] / added_b[3]),
            "adjusted_followup_probability_difference": str(added_b[6]),
            "adjusted_followup_95_normal_envelope": list(map(str, linear_envelope([
                (1, *map(F, panels["B"]["auction_minus_direct"][6]))
            ]))),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
