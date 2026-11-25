"""Recompute receiving-side diagnostics from published Cambridge housing tables."""

from fractions import Fraction as F
from itertools import combinations
import json
from math import sqrt

ARTICLE = "https://doi.org/10.1257/aer.20190516"
APPENDIX = "https://www.aeaweb.org/content/file?id=15000"
PACKAGE = "https://doi.org/10.3886/E131162V1"
# Published Table 14. Each tuple is simulated mean, simulated SD, data mean, data SD.
PUBLISHED = {
    "Corcoran Park": ("3.06", "0.97", "2.85", "1.57"),
    "East Cambridge": ("5.60", "1.99", "3.91", "1.05"),
    "Jackson Gardens": ("6.79", "1.63", "2.39", "1.47"),
    "Jefferson Park": ("1.15", "0.52", "1.79", "1.23"),
    "Lincoln Way": ("4.26", "1.25", "3.54", None),
    "Mid Cambridge": ("5.98", "2.20", "3.91", "1.05"),
    "Newtowne Court": ("2.36", "0.77", "2.18", "1.65"),
    "Putnam Gardens": ("3.67", "1.04", "2.62", "2.10"),
    "River Howard Homes": ("6.73", "2.16", "3.91", "1.05"),
    "Roosevelt Low-Rise": ("2.55", "0.78", "3.04", "1.33"),
    "Washington Elms": ("2.58", "0.78", "3.01", "2.03"),
    "Woodrow Wilson": ("4.65", "1.70", "1.98", "0.64"),
    "Roosevelt Mid-Rise": ("5.65", "2.12", "1.88", "0.09"),
}
STAGES = {"predicted_eligible": 6818, "initial_choice": 1725, "final_choice": 573,
          "received_offer": 163}


def waiting_diagnostics(rows, horizon=F(3)):
    """Compare development means as printed, not applicant-level wait distributions."""
    errors = {site: s - o for site, (s, _, o, _) in rows.items()}
    mean_error = sum(errors.values()) / len(rows)
    mean_absolute_error = sum(abs(e) for e in errors.values()) / len(rows)
    mean_squared_error = sum(e*e for e in errors.values()) / len(rows)
    rank = {"concordant": [], "reversed": [], "tied_as_published": []}
    for a, b in combinations(rows, 2):
        slope = (rows[a][0] - rows[b][0]) * (rows[a][2] - rows[b][2])
        rank["concordant" if slope > 0 else "reversed" if slope < 0
             else "tied_as_published"].append((a, b))
    simulated = sorted(x for x, (s, _, _, _) in rows.items() if s <= horizon)
    observed = sorted(x for x, (_, _, o, _) in rows.items() if o <= horizon)
    loo_errors = [e - (sum(errors.values()) - e) / (len(rows) - 1)
                  for e in errors.values()]
    return {
        "errors_sim_minus_data_years": errors,
        "equal_development_weight_mean_error_years": mean_error,
        "equal_development_weight_mae_years": mean_absolute_error,
        "equal_development_weight_mse_years_squared": mean_squared_error,
        "equal_development_weight_rmse_years": round(sqrt(mean_squared_error), 6),
        "pairwise_counts": {k: len(v) for k, v in rank.items()},
        "strict_reversals": rank["reversed"],
        "mean_wait_screen": {"years": horizon, "simulated": simulated, "data": observed,
                             "disagrees": sorted(set(simulated) ^ set(observed))},
        "mean_shift_leave_one_development_out_mae_years": sum(map(abs, loo_errors)) / len(rows),
    }


def moment_witness(mean, sd, ratio, deadline):
    """Two-point probability law with specified population moments and nonnegative waits."""
    mean, sd, ratio, deadline = map(F, (mean, sd, ratio, deadline))
    if sd <= 0 or ratio <= 0:
        raise ValueError("Standard deviation and ratio must be positive")
    low, high = mean - sd * ratio, mean + sd / ratio
    if low < 0:
        raise ValueError("Waits must be nonnegative")
    p = 1 / (1 + ratio**2)
    distribution = ((low, p), (high, 1-p))
    return {"law_years_and_probability": distribution,
            "mean_years": sum(x*w for x, w in distribution),
            "variance_years_squared": sum((x-mean)**2*w for x, w in distribution),
            "chance_by_deadline": sum(w for x, w in distribution if x <= deadline)}


def report():
    rows = {site: tuple(F(x) if x is not None else None for x in fields)
            for site, fields in PUBLISHED.items()}
    d = waiting_diagnostics(rows)
    return {
        "sources": {"article": ARTICLE, "stages_table11": APPENDIX + "#page=26",
                    "waits_table14": APPENDIX + "#page=27", "archive": PACKAGE},
        "published_estimation_sample_stages": STAGES,
        "stage_count_ratios_not_transition_estimates": {
            "initial_per_predicted_eligible": F(STAGES["initial_choice"], STAGES["predicted_eligible"]),
            "final_per_initial": F(STAGES["final_choice"], STAGES["initial_choice"]),
            "offer_per_final": F(STAGES["received_offer"], STAGES["final_choice"]),
            "offer_per_initial": F(STAGES["received_offer"], STAGES["initial_choice"]),
        },
        "published_development_waits_years": {
            site: dict(zip(("sim_mean", "sim_sd", "data_mean", "data_sd"), fields))
            for site, fields in PUBLISHED.items()},
        "mean_wait_diagnostics": d,
        "nonidentification_example": {
            "scope": "hypothetical population laws matching two rounded published moments, not fitted distributions",
            "development": "Jackson Gardens",
            "deadline_years": 3,
            "witnesses": [moment_witness(rows["Jackson Gardens"][2], rows["Jackson Gardens"][3], r, 3)
                          for r in (F(1, 2), F(3, 2))],
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
