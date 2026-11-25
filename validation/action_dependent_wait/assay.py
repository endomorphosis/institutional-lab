"""Sensitivity to action-dependent placement timing in the fixed exit contrast."""
from fractions import Fraction as F
import json

from validation.audit_silence_attention.assay import audit_inputs
from validation.informative_audit_silence.assay import GAIN
from validation.procurement_exit.assay import settle
from validation.wait_deadline_bounds.assay import report as wait_report

# Multiply the original receipt-payoff inequality by 155/4.
SPLIT, LAWFUL, CUTOFF = 95, 60, 31


def score(t_lawful, t_split):
    return SPLIT * t_split - LAWFUL * t_lawful


def score_interval(p_lawful, p_split, q_lawful, q_split):
    """Sharp score range over a product of admissible conditional-law sets.

    Positive eventual placement scales q in (low, high]; zero collapses it.
    """
    p_lawful, p_split = map(F, (p_lawful, p_split))
    ll, lh = map(F, q_lawful)
    sl, sh = map(F, q_split)
    if not (0 <= p_lawful <= 1 and 0 <= p_split <= 1
            and 0 <= ll < lh <= 1 and 0 <= sl < sh <= 1):
        raise ValueError("expected placement probabilities and nonempty conditional intervals")
    lower = score(p_lawful * lh, p_split * sl)
    upper = score(p_lawful * ll, p_split * sh)
    lower_open = p_split > 0
    return {
        "infimum": lower,
        "supremum": upper,
        "infimum_attained": not lower_open,
        "supremum_attained": p_lawful == 0,
        "strict_deterrence_possible": upper > CUTOFF,
        "strict_deterrence_guaranteed": lower > CUTOFF or (lower == CUTOFF and lower_open),
    }


def report():
    obs, _ = audit_inputs()
    cost = sum(settle(True, (1, 1))["destination_receipts"].values())
    lawful, split = (cost * x["silence"] for x in obs)
    assert tuple(F(155, 4) * x for x in (split, lawful, GAIN)) == (SPLIT, LAWFUL, CUTOFF)
    rows = []
    prior = wait_report()["scenarios"]
    for row in prior:
        lower, higher = row["strict_infimum_cdf"], row["attained_maximum_cdf"]
        interval = (lower, higher)
        rows.append({
            "assumed_max_wait_years": row["assumed_max_wait_years"],
            "same_law_p_one_upper_score": score(higher, higher),
            "action_specific_p_one_score_interval": score_interval(1, 1, interval, interval),
        })
    four = prior[0]
    high = four["maximum_witness"]
    low = four["near_infimum_witnesses"][-1]
    q_hi, q_lo = high["cdf_at_deadline"], low["cdf_at_deadline"]
    return {
        "scope": "hypothetical product of action-specific law sets with unchanged audit and gain",
        "strict_score_cutoff": CUTOFF,
        "score_coefficients": {"split": SPLIT, "lawful": -LAWFUL},
        "scenarios": rows,
        "four_year_swap_at_p_one": {
            "same_moment_laws": {"higher_deadline_probability": high, "lower_deadline_probability": low},
            "score_if_split_has_higher_probability": score(q_lo, q_hi),
            "score_if_lawful_has_higher_probability": score(q_hi, q_lo),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
