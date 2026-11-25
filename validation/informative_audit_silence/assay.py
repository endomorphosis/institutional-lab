"""Exact resident response to a report or silence under a public reporting rule."""

from fractions import Fraction as F
from itertools import product
import json

from validation.procurement_exit.assay import PROJECT_FLAG_RATES, settle

PRIOR = F("1/2")
EXIT_THRESHOLD = F("11/20")
GAIN = F("4/5")
SIGNALS = ("adverse", "favorable", "silence")
RULES = {"uniform": (F("1/2"), F("1/2")), "favorable_only": (F(0), F("20/31"))}


def probability(x):
    value = F(x)
    if not 0 <= value <= 1:
        raise ValueError("Probability outside [0,1]")
    return value


def observed(adverse_rate, release_adverse, release_favorable):
    a, ra, rf = map(probability, (adverse_rate, release_adverse, release_favorable))
    released_adverse, released_favorable = a * ra, (1 - a) * rf
    return dict(zip(SIGNALS, (released_adverse, released_favorable,
                              1 - released_adverse - released_favorable)))


def posterior(prior, lawful_likelihood, split_likelihood):
    prior, lawful, split = map(probability, (prior, lawful_likelihood, split_likelihood))
    mass = (1 - prior) * lawful + prior * split
    return prior * split / mass if mass else None


def evaluate(rule, threshold=EXIT_THRESHOLD, capacity=(1, 1), *, prior=PRIOR,
             rates=PROJECT_FLAG_RATES, use_silence=True):
    """Compare the actions of one origin, treating the shared prior as fixed."""
    threshold, prior = probability(threshold), probability(prior)
    lawful, split = (observed(rate, *rule) for rate in rates)
    paths = {}
    for signal in SIGNALS:
        l, f = lawful[signal], split[signal]
        belief = posterior(prior, l, f)
        # Both feasible actions must have defined responses for deviations.
        # With an interior prior, mass is zero only if both actions give zero.
        if belief is None and (l or f):
            raise ValueError("Off-support deviation: use an interior prior or specify beliefs")
        perceived = belief if use_silence or signal != "silence" else prior
        apply = belief is not None and perceived is not None and perceived > threshold
        trace = settle(apply, capacity)
        paths[signal] = {
            "lawful_likelihood": l, "split_likelihood": f, "posterior_split": belief,
            "belief_used_for_decision": perceived, "apply": apply, "receipt_loss": sum(
                trace["destination_receipts"].values()),
            "allocation": trace,
        }

    def expected(key, statistic):
        return sum(p[key] * statistic(p) for p in paths.values())

    loss = {action: expected(f"{action}_likelihood", lambda p: p["receipt_loss"])
            for action in ("lawful", "split")}
    moves = {action: expected(f"{action}_likelihood", lambda p: len(p["allocation"]["moves"]))
             for action in ("lawful", "split")}
    advantage = GAIN - (loss["split"] - loss["lawful"])
    return {
        "reference_report_rate": (1 - prior) * (1 - lawful["silence"]) +
            prior * (1 - split["silence"]),
        "expected_loss": loss, "expected_moves": moves, "signals": paths,
        "split_advantage": advantage,
        "choice": "split" if advantage > 0 else "lawful" if advantage < 0 else "tie",
    }


def report():
    showcase = {name: evaluate(rule) for name, rule in RULES.items()}
    comparisons = []
    for (name, rule), (control, threshold, capacity, use) in product(RULES.items(), (
        ("higher_moving_threshold", F("13/20"), (1, 1), True),
        ("threshold_exactly_selective_silence", F("19/31"), (1, 1), True),
        ("no_vacancies", EXIT_THRESHOLD, (0, 0), True),
        ("silence_treated_as_prior", EXIT_THRESHOLD, (1, 1), False),
    )):
        row = evaluate(rule, threshold, capacity, use_silence=use)
        comparisons.append({"control": control, "rule": name, "threshold": threshold,
                            "capacity": capacity, "choice": row["choice"],
                            "split_advantage": row["split_advantage"],
                            "applied_on": [s for s in SIGNALS if row["signals"][s]["apply"]]})
    return {"scope": "fixed reference prior, synthetic; not a Bayesian equilibrium or field estimate",
            "prior_split": PRIOR, "private_split_gain": GAIN, "threshold": EXIT_THRESHOLD,
            "underlying_adverse_rates_lawful_split": PROJECT_FLAG_RATES,
            "release_rates_adverse_favorable": RULES, "matched_case": showcase,
            "controls": comparisons}


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
