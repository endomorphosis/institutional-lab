"""Transport historical reign distributions into a conditional exposure replay."""

import hashlib
import json
from collections import Counter
from fractions import Fraction as F

from empirical.regional_tax_base.levy_discipline_horizon import report as fiscal
from empirical.regional_tax_base.levy_exposure_horizon import evaluate, sharp_bounds
from empirical.succession.ruler_records import ROOT, SOURCE, load_extract


def durations(records, cap):
    """Lower, upper and printed-year horizon draws for the accession cohort.

    Only the printed-year sensitivity trusts the source's printed end for
    records with no terminal row. The envelope allows any unobserved
    extension through the cap; it need not agree with that printed date.
    """
    if type(cap) is not int or cap < 1:
        raise ValueError("cap must be a positive integer")
    lower, upper, printed = [], [], []
    for row in records:
        if row.first != row.accession:
            continue
        if not row.accession <= row.last <= row.printed_end or row.terminal_observed not in (0, 1):
            raise ValueError("invalid reign endpoint")
        if row.terminal_observed and row.last != row.printed_end:
            raise ValueError("observed terminal row must agree with printed end")
        observed_horizon = min(cap, row.last-row.accession+1)
        lower.append(observed_horizon)
        upper.append(observed_horizon if row.terminal_observed else cap)
        printed.append(min(cap, row.printed_end-row.accession+1))
    if not lower:
        raise ValueError("no reigns observed from accession")
    return lower, upper, printed


def _decision(gain, bounds):
    low, high = bounds
    if gain < low:
        return "strict_restraint_for_all_completions"
    if high < gain:
        return "strict_deviation_for_all_completions"
    if low == high == gain:
        return "tie_for_all_completions"
    return "no_uniform_strict_decision"


def replay(records, cap, discount, first, tail, gain):
    lower, upper, printed = durations(records, cap)
    n = len(lower)

    def evaluate_completion(draws):
        mean = F(sum(draws), n)
        expected = evaluate(first, tail, discount, 1,
                            ((h, F(k, n)) for h, k in Counter(draws).items()))["expected_private_loss"]
        plugin = sharp_bounds(first, tail, discount, 1, 1, mean, cap)["loss_bounds"][1]
        return {"mean": mean, "expected_loss": expected, "mean_only_loss": plugin}

    lo, hi, pt = (evaluate_completion(draws) for draws in (lower, upper, printed))
    actual = [lo["expected_loss"], hi["expected_loss"]]
    mean_only = [lo["mean_only_loss"], hi["mean_only_loss"]]
    return {
        "n_reigns": n,
        "n_horizons_unresolved_below_cap": sum(l != u for l, u in zip(lower, upper)),
        "mean_horizon_bounds": [lo["mean"], hi["mean"]],
        "exposure_loss_bounds": actual,
        "mean_only_loss_bounds": mean_only,
        "printed_end_sensitivity": pt,
        "decision_with_duration_distribution": _decision(gain, actual),
        "decision_with_mean_only": _decision(gain, mean_only),
    }


def report():
    rows = load_extract()
    prior = fiscal()
    first, tail = prior["durable_first_gap"], prior["durable_stationary_tail_gap"]
    gain = 1_600_000
    return {
        "scope": "Historical nominal reign lengths replayed in a hypothetical ruler-only exposure model.",
        "source": SOURCE,
        "reign_extract_sha256": hashlib.sha256((ROOT / "reigns.csv").read_bytes()).hexdigest(),
        "all_records": len(rows),
        "polities": len({r.polity for r in rows}),
        "late_entry_exclusions": sum(r.first != r.accession for r in rows),
        "first_public_gap": first,
        "stationary_public_tail": tail,
        "private_exposure_multiplier_during_reign": 1,
        "private_exposure_after_reign": 0,
        "illustrative_immediate_gain": gain,
        "cases": {str(cap): {q: replay(rows, cap, q, first, tail, gain)
                             for q in ("0.95", "0.99", "1")}
                  for cap in (45, 89)},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
