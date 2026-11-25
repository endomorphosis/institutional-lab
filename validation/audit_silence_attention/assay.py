"""Separate a published disclosure replay from a synthetic attention sensitivity."""

from fractions import Fraction as F
import json

from validation.informative_audit_silence.assay import (
    EXIT_THRESHOLD, GAIN, PRIOR, PROJECT_FLAG_RATES, RULES, SIGNALS, observed,
    posterior, probability,
)
from validation.procurement_exit.assay import settle

ARTICLE = "https://doi.org/10.1257/mic.20180217"
TABLE = "https://spaces-cdn.owlstown.com/blobs/429g2po3r7os09zfdjdagcaolhxs#page=15"
# Table 1, states ordered from lowest to highest, using counts (not rounded rates).
PUBLISHED = {
    "random_roles_no_feedback": (
        (568, 552, 507, 540, 533), (61, 235, 395, 500, 495),
        "1.802", "2.283", "0.481",
    ),
    "random_roles_repeated_feedback": (
        (421, 406, 400, 383, 415), (47, 204, 339, 366, 394),
        "1.680", "1.897", "0.217",
    ),
}


def replay_table():
    rows = {}
    for label, (drawn, shown, mean, guess, gap) in PUBLISHED.items():
        silent = tuple(d - s for d, s in zip(drawn, shown, strict=True))
        n = sum(silent)
        reconstructed = F(sum(i * count for i, count in enumerate(silent, 1)), n)
        if abs(reconstructed - F(mean)) > F(1, 2000):
            raise ValueError("Reconstructed silent score disagrees with its printed rounding")
        if F(guess) - F(mean) != F(gap):
            raise ValueError("Published rounded gap is inconsistent")
        rows[label] = {
            "drawn_by_state": drawn, "revealed_by_state": shown,
            "silent_by_state": silent, "silent_rounds": n,
            "silent_lowest_two_share": F(sum(silent[:2]), n),
            "silent_score_mean_reconstructed": reconstructed,
            "silent_score_mean_published_rounded": mean,
            "guess_mean_published_rounded": guess,
            "guess_minus_score_published_rounded": gap,
        }
    start, end = rows.values()
    selection = F(end["silent_score_mean_published_rounded"]) - F(
        start["silent_score_mean_published_rounded"])
    gap_change = F(end["guess_minus_score_published_rounded"]) - F(
        start["guess_minus_score_published_rounded"])
    return {
        "article": ARTICLE, "table_1": TABLE, "treatments": rows,
        "rounded_guess_mean_change": selection + gap_change,
        "rounded_realized_silent_score_mean_change": selection,
        "rounded_overguess_gap_change": gap_change,
        "scope": "published aggregates; descriptive decomposition, not a fitted migration parameter",
    }


def audit_inputs():
    obs = tuple(observed(rate, *RULES["favorable_only"]) for rate in PROJECT_FLAG_RATES)
    post = {s: posterior(PRIOR, obs[0][s], obs[1][s]) for s in SIGNALS}
    return obs, post


def sweep(cohorts, capacity=(1, 1)):
    """A public cohort-level lottery, independent of the ruler and audit.

    Each draw chooses one common w for a whole bundled application decision.
    It is not independent attention assignment among households in the same market.
    """
    cohorts = [(probability(w), probability(mass)) for w, mass in cohorts]
    if sum(mass for _, mass in cohorts) != 1:
        raise ValueError("Cohort masses must sum to one")
    obs, post = audit_inputs()
    chances = {}
    for s, belief in post.items():
        if belief is None:
            continue
        chances[s] = sum(mass for w, mass in cohorts
                         if (PRIOR + w * (belief - PRIOR) if s == "silence" else belief)
                         > EXIT_THRESHOLD)
    trace = settle(True, capacity)
    units, movers = sum(trace["destination_receipts"].values()), len(trace["moves"])
    loss = tuple(sum(likelihood[s] * q * units for s, q in chances.items())
                 for likelihood in obs)
    moves = tuple(sum(likelihood[s] * q * movers for s, q in chances.items())
                  for likelihood in obs)
    advantage = GAIN - (loss[1] - loss[0])
    return {
        "cohort_weight_and_mass": cohorts, "mean_attention_weight": sum(w * m for w, m in cohorts),
        "apply_probability_by_signal": chances, "lawful_split_receipt_losses": loss,
        "lawful_split_moves": moves, "split_advantage": advantage,
        "strict_choice": "split" if advantage > 0 else "lawful" if advantage < 0 else "tie",
    }


def report():
    obs, post = audit_inputs()
    cutoff = (EXIT_THRESHOLD - PRIOR) / (post["silence"] - PRIOR)
    silent_delta = obs[1]["silence"] - obs[0]["silence"]
    max_loss = sum(settle(True, (1, 1))["destination_receipts"].values())
    mass_cutoff = GAIN / (max_loss * silent_delta)
    return {
        "published_disclosure_replay": replay_table(),
        "synthetic": {
            "scope": "fixed prior and committed disclosure; cohort attention is not empirically fitted",
            "prior": PRIOR, "bayesian_silence_probability": post["silence"],
            "strict_attention_cutoff": cutoff,
            "strict_passing_cohort_mass_cutoff_with_two_vacancies": mass_cutoff,
            "homogeneous": {str(w): sweep(((w, 1),))
                            for w in (F(0), F(11, 25), cutoff, F(9, 20), F(1, 2), F(1))},
            "polarized_same_mean_as_half": sweep(((0, F(1, 2)), (1, F(1, 2)))),
            "cohort_mass_exactly_indifferent": sweep(((0, 1 - mass_cutoff), (1, mass_cutoff))),
            "no_vacancies_full_attention": sweep(((1, 1),), (0, 0)),
        }
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
