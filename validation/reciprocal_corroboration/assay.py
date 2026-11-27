"""Partial identification of a both-flags enforcement rule at fixed marginals."""

import json
from fractions import Fraction as F

from validation.reciprocal_service_monitoring.assay import compare


def _pct(value, label):
    if type(value) not in (int, F) or not 0 <= value <= 1:
        raise ValueError(f"{label} must be an exact int or Fraction in [0, 1]")
    return F(value)


def joint_bounds(left, right):
    """Sharp bounds on both flags given the individual probabilities."""
    left, right = _pct(left, "left marginal"), _pct(right, "right marginal")
    return max(F(0), left + right - 1), min(left, right)


def joint_table(left, right, both):
    """Conditional distribution of the two flags given the true donor action."""
    low, high = joint_bounds(left, right)
    both = _pct(both, "both flags")
    if not low <= both <= high:
        raise ValueError("both flags is incompatible with the supplied marginals")
    return {
        "both": both,
        "left_only": left - both,
        "right_only": right - both,
        "neither": 1 - left - right + both,
    }


def bounds(false_marginals, detection_marginals, *, grace=0):
    """Sharp payoff range without independence, fixing the prior half discount.

    The conditional tables may differ between compliance and refusal. The lower
    payoff combines the most joint false flags with the fewest joint detections.
    """
    fmin, fmax = joint_bounds(*false_marginals)
    smin, smax = joint_bounds(*detection_marginals)

    def certificate(f, s):
        payoff = compare(f, s, grace)
        return {
            "complying_donor_table": joint_table(*false_marginals, f),
            "refusing_donor_table": joint_table(*detection_marginals, s),
            "honor_minus_refuse": payoff["gain_from_honoring"],
        }

    lo, hi = certificate(fmax, smin), certificate(fmin, smax)
    return {
        "grace_periods": grace,
        "joint_false_flag_interval": [fmin, fmax],
        "joint_detection_interval": [smin, smax],
        "minimum_certificate": lo,
        "maximum_certificate": hi,
        "strict_honor_under_all_couplings": lo["honor_minus_refuse"] > 0,
        "strict_honor_under_some_coupling": hi["honor_minus_refuse"] > 0,
    }


def report():
    f, s = F(1, 5), F(79, 100)
    cases = {}
    for rho in (F(0), F(641, 741), F(9, 10), F(1)):
        # Optional sensitivity slice: with chance rho draw one common flag,
        # otherwise draw independent flags, conditional on each true action.
        fj, sj = rho * f + (1 - rho) * f**2, rho * s + (1 - rho) * s**2
        cases[str(rho)] = {
            "joint_false_flag_probability": fj,
            "joint_refusal_detection_probability": sj,
            "honor_minus_refuse": compare(fj, sj, 0)["gain_from_honoring"],
        }
    return {
        "scope": "Synthetic marginals, not measured accuracies or dependence.",
        "each_monitors_false_flag_probability": f,
        "each_monitors_refusal_detection_probability": s,
        "single_monitor_honor_minus_refuse": compare(f, s, 0)["gain_from_honoring"],
        "immediate_cutoff_sharp_range": bounds((f, f), (s, s)),
        "one_future_grace_period_sharp_range": bounds((f, f), (s, s), grace=1),
        "common_draw_probability_sensitivity": cases,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
