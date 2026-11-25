"""Sharp deadline bounds for a high second moment and a finite assumed support."""

from fractions import Fraction as F
import json

from empirical.cambridge_waitlist.replay import PUBLISHED
from validation.audit_silence_attention.assay import audit_inputs
from validation.informative_audit_silence.assay import GAIN
from validation.procurement_exit.assay import settle


def bounds(mean, moment2, deadline, ceiling):
    """Return (unattained infimum, attained maximum) of P(X <= deadline).

    This branch requires 0 < mean < deadline, deadline*mean < moment2
    and moment2 < ceiling*mean. Other moment regimes are not inferred.
    """
    m, v, d, u = map(F, (mean, moment2, deadline, ceiling))
    if not (0 < m < d and d*m < v < u*m):
        raise ValueError("Need 0 < mean < deadline and deadline*mean < moment2 < ceiling*mean")
    return 1 - ((u+d)*m-v)/(u*d), 1 - (v-d*m)/(u*(u-d))


def law(mean, moment2, middle, ceiling):
    """The unique matching law on [0, middle, ceiling], if nonnegative."""
    m, v, a, u = map(F, (mean, moment2, middle, ceiling))
    if not 0 < a < u:
        raise ValueError("Expected a strict interior support point")
    pa = (u*m-v)/(a*(u-a))
    pu = (v-a*m)/(u*(u-a))
    p0 = 1-pa-pu
    if min(p0, pa, pu) < 0:
        raise ValueError("Moment law has a negative mass")
    return ((F(0), p0), (a, pa), (u, pu))


def summarize(law_points, deadline):
    return {
        "years_and_mass": law_points,
        "mean": sum(x*p for x, p in law_points),
        "second_moment": sum(x*x*p for x, p in law_points),
        "cdf_at_deadline": sum(p for x, p in law_points if x <= deadline),
    }


def report():
    # Published moments are rounded. Treat them as exact hypothetical targets.
    _, _, mean, sd = PUBLISHED["Jackson Gardens"]
    m, s, d = F(mean), F(sd), F(3)
    v = m*m+s*s
    obs, _ = audit_inputs()
    cost = sum(settle(True, (1, 1))["destination_receipts"].values())
    lawful, split = (cost * x["silence"] for x in obs)
    contrast = split-lawful
    target = GAIN/contrast
    rows = []
    for u in (F(4), F(9, 2), F(5), F(10)):
        lo, hi = bounds(m, v, d, u)
        rows.append({
            "assumed_max_wait_years": u,
            "strict_infimum_cdf": lo, "attained_maximum_cdf": hi,
            "maximum_witness": summarize(law(m, v, d, u), d),
            "near_infimum_witnesses": [
                summarize(law(m, v, d+eps, u), d)
                for eps in (F(1, 10), F(1, 100), F(1, 1000))
            ],
            "lawful_receipt_loss_interval_open_closed": [lawful*lo, lawful*hi],
            "split_advantage_interval_closed_open": [GAIN-contrast*hi, GAIN-contrast*lo],
            "strict_deterrence_possible": hi > target,
            "strict_deterrence_guaranteed": lo >= target,
        })
    return {
        "scope": "hypothetical distributions conditional on eventual placement; no support ceiling is inferred",
        "mean_years": m, "standard_deviation_years": s, "second_moment_years_squared": v,
        "deadline_years": d, "mechanism_strict_timely_probability_cutoff": target,
        "scenarios": rows,
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
