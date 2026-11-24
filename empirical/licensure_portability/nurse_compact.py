"""Separate observed compact outcomes from unidentified worker transitions."""

from fractions import Fraction
import json


SOURCE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC13655451/"
# Tiunn et al. (2026), Table 2 and accompanying results text.
# Coefficients and SEs use basis points of the underlying share.
STUDY = {
    "interstate_rn_inflow": {
        "period": (2010, 2023),
        "baseline_twfe": (18, 56, 364, "0.76"),
        "controlled_twfe": (27, 61, 310, "0.67"),
    },
    "license_employment_mismatch": {
        "period": (2015, 2023),
        "baseline_twfe": (-532, 204, 234, "0.015"),
        "controlled_twfe": (-330, 163, 206, "0.054"),
    },
}


def _count(n):
    return type(n) is int and 0 <= n <= 10**12


def measures(acs_rn_mover_weight, acs_rn_workforce_weight, active_license_records,
             oews_payroll_count):
    """Return exact observables with deliberately distinct data universes.

    Integers can express actual counts or commonly scaled ACS weights.
    Payroll records can exceed license records: no one-person linkage is
    assumed. A missing (zero) denominator is undefined, never imputed zero.
    """
    if not all(map(_count, (acs_rn_mover_weight, acs_rn_workforce_weight,
                            active_license_records, oews_payroll_count))):
        raise ValueError("Expected bounded nonnegative integer counts or weights")
    if acs_rn_mover_weight > acs_rn_workforce_weight:
        raise ValueError("ACS movers must be a subset of its workforce denominator")
    inflow = (Fraction(acs_rn_mover_weight, acs_rn_workforce_weight)
              if acs_rn_workforce_weight else None)
    mismatch = (1 - Fraction(oews_payroll_count, active_license_records)
                if active_license_records else None)
    return {"interstate_rn_inflow": inflow, "license_employment_mismatch": mismatch}


def activation_bounds(population, opening_employed, closing_employed):
    """Sharp two-snapshot bounds for an idealized fixed local cohort.

    Each person has exactly one employment label at each boundary. The
    returned activation counts mean inactive at opening, active at closing,
    not every within-window reentry spell. This is not applicable directly
    to unlinked NCSBN/OEWS counts.
    """
    if not all(map(_count, (population, opening_employed, closing_employed))):
        raise ValueError("Expected bounded nonnegative integer cohort counts")
    if max(opening_employed, closing_employed) > population:
        raise ValueError("Employee counts cannot exceed the fixed cohort")
    lower = max(0, closing_employed-opening_employed)
    upper = min(population-opening_employed, closing_employed)

    def witness(activated):
        separated = opening_employed + activated - closing_employed
        return {
            "inactive_to_employed": activated,
            "employed_to_inactive": separated,
            "remained_employed": opening_employed-separated,
            "remained_inactive": population-opening_employed-activated,
        }

    return {"minimum_activation": witness(lower), "maximum_activation": witness(upper)}


def dossier():
    # Illustrative synthetic levels, not state counts or fitted counterfactuals.
    # A shared separate ACS-weight pair holds residential mobility fixed.
    opening = (77, 2500, 53000, 29150)
    cases = {
        "opening": opening,
        "employment_count_only": (77, 2500, 53000, 30899),
        "license_record_count_only": (77, 2500, 50000, 29150),
    }
    synthetic = {}
    for name, counts in cases.items():
        synthetic[name] = {
            "counts": counts,
            "shares": {k: str(v) for k, v in measures(*counts).items()},
        }
    return {
        "schema": "institutional-lab/licensure-portability/v1",
        "published_observation": {
            "source": SOURCE, "doi": "10.1093/haschl/qxag221", "states": 26,
            "first_time_adopters": 12, "comparison_states": 14,
            "coefficient_source": "Table 2 and Results text",
            "result_fields": ("estimate_bp", "state_clustered_se_bp", "state_years", "reported_p"),
            "outcomes": STUDY,
        },
        "synthetic_ratio_witness": {
            "count_fields": ("acs_rn_mover_weight", "acs_rn_workforce_weight",
                             "active_license_records", "oews_payroll_count"),
            "frames": synthetic,
        },
        "synthetic_closed_cohort": {
            "population": 100000, "opening_employed": 55000, "closing_employed": 58300,
            "bounds": activation_bounds(100000, 55000, 58300),
        },
        "scope": "Published estimates are not re-estimated. Synthetic witnesses are not calibration.",
    }


if __name__ == "__main__":
    print(json.dumps(dossier(), indent=2, sort_keys=True))
