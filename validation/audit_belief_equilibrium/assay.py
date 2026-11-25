"""Enumerate equilibria of the two fixed audit-release rules using exact fractions."""

from fractions import Fraction as F
import json

from validation.informative_audit_silence.assay import (
    EXIT_THRESHOLD, GAIN, PROJECT_FLAG_RATES, RULES, SIGNALS, observed, posterior,
)
from validation.procurement_exit.assay import settle


def solve(rule, capacity=(1, 1), *, allow_tie_lottery=True):
    """Exhaust the endpoints, threshold ties, and open intervals between them."""
    lawful, split = (observed(rate, *rule) for rate in PROJECT_FLAG_RATES)
    if any(bool(lawful[s]) != bool(split[s]) for s in SIGNALS):
        raise ValueError("One-action support requires a separate off-path belief rule")
    signals = [s for s in SIGNALS if lawful[s]]
    t = EXIT_THRESHOLD
    thresholds = {s: t * lawful[s] / (t * lawful[s] + (1 - t) * split[s])
                  for s in signals}
    if allow_tie_lottery and len(set(thresholds.values())) != len(thresholds):
        raise ValueError("Coincident thresholds need a joint tie-response solver")
    points = sorted({F(0), F(1), *thresholds.values()})
    trace = settle(True, capacity)
    cost = sum(trace["destination_receipts"].values())
    stock = len(trace["moves"])

    def apply(p):
        return {s: F(p > thresholds[s]) for s in signals}

    def loss(prob, chance):
        return sum(prob[s] * chance[s] * cost for s in signals)

    def adv(chance):
        return GAIN - (loss(split, chance) - loss(lawful, chance))

    def record(p, chance):
        return {
            "split_probability": p,
            "apply_probability_by_signal": chance,
            "posterior_split_by_signal": {s: posterior(p, lawful[s], split[s])
                                          for s in signals},
            "receipt_loss_conditional_on_lawful": loss(lawful, chance),
            "receipt_loss_conditional_on_split": loss(split, chance),
            "moves_conditional_on_lawful": sum(lawful[s] * chance[s] * stock
                                               for s in signals),
            "publication_probability": (1 - p) * (1 - lawful["silence"]) +
            p * (1 - split["silence"]),
            "split_advantage": adv(chance),
        }

    regions = []
    for lo, hi in zip(points, points[1:]):
        a = adv(apply((lo + hi) / 2))
        if not a:
            raise ValueError("An open interval of equilibria needs a set-valued report")
        regions.append({"open_prior_interval": [lo, hi], "split_advantage": a})

    equilibria = []
    for p in points:
        chance = apply(p)
        if p in (0, 1):
            a = adv(chance)
            if (p == 0 and a <= 0) or (p == 1 and a >= 0):
                equilibria.append(record(p, chance))
            continue
        if not allow_tie_lottery:
            if not adv(chance):
                equilibria.append(record(p, chance))
            continue
        (signal,) = [s for s in signals if thresholds[s] == p]
        slope = cost * (split[signal] - lawful[signal])
        if not slope:
            if not adv(chance):
                raise ValueError("A continuum of tie responses needs a set-valued report")
            continue
        rate = adv(chance) / slope
        if 0 <= rate <= 1:
            chance[signal] = rate
            assert adv(chance) == 0
            equilibria.append(record(p, chance))
    return {"prior_thresholds": thresholds, "open_regions": regions,
            "equilibria": equilibria, "receipt_loss_if_apply": cost,
            "moves_if_apply": stock}


def report():
    return {"scope": "synthetic one-period game with common public randomizer at ties",
            "private_split_gain": GAIN, "resident_exit_threshold": EXIT_THRESHOLD,
            "release_rates_adverse_favorable": RULES,
            "main": {name: solve(rule) for name, rule in RULES.items()},
            "no_vacancies": {name: solve(rule, (0, 0)) for name, rule in RULES.items()},
            "no_tie_lottery": {name: solve(rule, allow_tie_lottery=False)
                               for name, rule in RULES.items()}}


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
