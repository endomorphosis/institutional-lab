"""Replay fixed-mean claim risk under redrawn versus persistent risk types."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json

from empirical.succession import successor_delay_survival as prior

MEAN = F(199, 200)
LOW_TYPES = tuple(map(F, (".995", ".99", ".975", ".95", ".90")))
BASELINE_SHA = "19eef8bf61e11d31fd3afd0ca1f5062247512cd53cff5fae2ca0cfcf68213da6"


def survival_vectors(mean, vulnerable, cap):
    """Same age-one survival, independent redraws versus a fixed type per claim."""
    if (type(vulnerable) not in (int, F) or type(mean) not in (int, F)
            or not 0 <= vulnerable <= mean < 1 or type(cap) is not int or cap < 2):
        raise ValueError("require exact 0 <= vulnerable <= mean < 1 and a cap of at least two")
    weight = (1 - F(mean)) / (1 - vulnerable)
    redrawn = tuple(F(mean)**age for age in range(cap))
    persistent = tuple(1 - weight + weight * F(vulnerable)**age for age in range(cap))
    if redrawn[:2] != persistent[:2] or any(q < p for p, q in zip(redrawn, persistent, strict=True)):
        raise ArithmeticError("matched survival hierarchy failed")
    return weight, redrawn, persistent


def _value(coefficients, factors):
    if any(c < 0 for c in coefficients):
        raise ValueError("cash schedule cannot have negative exposure")
    return sum(c * x for c, x in zip(coefficients, factors, strict=True))


def _case(records, terminal, cap, discount, tail, gain, stake, coverage, reference, gap, risks):
    n, by_code = prior.prior.exposure_counts(records, terminal, cap, gap)
    histograms = [Counter(by_code[0][i]) + Counter(by_code[1][i]) for i in (0, 1)]
    bases = tuple(map(F, map(str, coverage["cost_without_retention"])))
    homogeneous = next(iter(risks.values()))[1]
    variants = {k: triple[2] for k, triple in risks.items()}
    delays = {}
    for delay in prior.delay_prior.DELAYS:
        policies = {}
        coefficients = zip(*(prior.cash_coefficients(h, delay, discount, tail, n)
                             for h in histograms), strict=True)
        for policy, pair in zip(prior.delay_prior.MODES, coefficients, strict=True):
            def margins(factors):
                return [b + stake * _value(c, factors) - gain for b, c in zip(bases, pair, strict=True)]

            old = reference["by_delay"][str(delay)][policy]["probes"][".995"]["loss_minus_gain_bounds"]
            original = margins(homogeneous)
            if original != list(map(F, old)):
                raise ArithmeticError("redrawn baseline disagrees with prior archive")
            scenarios = {}
            previous = original
            for rate, factors in variants.items():
                trial = margins(factors)
                if (trial[0] > trial[1] or any(x < y for x, y in zip(trial, previous, strict=True))
                        or (rate == str(MEAN) and trial != original)):
                    raise ArithmeticError("persistent-risk margin order or homogeneous control failed")
                scenarios[rate] = {
                    "loss_minus_gain_bounds": trial,
                    "increment_over_redrawn": [x - y for x, y in zip(trial, original, strict=True)],
                    "outcome": prior.prior.outcome(*trial, 0),
                }
                previous = trial
            policies[policy] = {"redrawn_bounds": original, "persistent": scenarios}
        delays[str(delay)] = policies
    cutoffs = {}
    for policy in prior.delay_prior.MODES:
        cutoffs[policy] = {
            rate: max((int(d) for d, row in delays.items()
                       if row[policy]["persistent"][rate]["loss_minus_gain_bounds"][0] > 0), default=None)
            for rate in variants
        }
    return dict(accession_reigns=n, by_delay=delays, latest_tested_strict_delay=cutoffs)


def report():
    p = prior.prior
    basis = prior.pinned("successor_stake_coverage_report.json", p.COVERAGE_SHA256)
    reference = prior.pinned("successor_delay_survival_report.json", BASELINE_SHA)
    for key, path in (("reign_extract_sha256", p.REIGNS / "reigns.csv"),
                      ("terminal_extract_sha256", p.TERMINALS / "terminal_codes.csv")):
        if sha256(path.read_bytes()).hexdigest() != basis[key]:
            raise ValueError(f"{key} mismatch")
    records = p.load_extract()
    terminal = {key: kin for key, (_, kin) in p.load_terminal().items()}
    gain, tail = map(p._exact, (basis["immediate_gain"], basis["stationary_public_tail"]))
    risks = {str(a): survival_vectors(MEAN, a, p.CAP) for a in LOW_TYPES}
    return {
        "schema": "institutional-lab/successor-persistent-claim-risk/v1",
        "coverage_sha256": p.COVERAGE_SHA256, "redrawn_reference_sha256": BASELINE_SHA,
        "cap": p.CAP, "fiscal_discount": p.DISCOUNT, "nominal_share": p.SHARE, "gain": gain,
        "shared_age_one_survival": MEAN,
        "persistent_scenarios": [
            {"vulnerable_survival_per_bin": rate, "vulnerable_weight": w,
             "robust_survival_per_bin": 1, "survival_at_ages_1_2_5_8": [qs[a] for a in (1, 2, 5, 8)]}
            for rate, (w, _, qs) in risks.items()
        ],
        "scope": [
            "Archive clock exposure with stipulated risk types, not observed claim hazards or cash.",
            "Independent redraws within a claim give mean**age; standing types affect survival selection.",
            "Risk type is stipulated independent of the archival clock and both link screens.",
            "Compare expected loss to gain using the existing clock completions, with no cash promised at a missed date.",
            "No claim about common shocks across multiple claims, empirical causal effects or regime rankings.",
        ],
        "cases": {
            name: _case(records, terminal, p.CAP, p.DISCOUNT, tail, gain, p.SHARE,
                        basis["cases"]["45_bins_at_.99_" + name], reference["cases"][name], gap, risks)
            for name, gap in prior.delay_prior.SAME_CLOCKS
        },
    }


def pretty(value):
    return json.dumps(value, default=str, sort_keys=True, indent=2) + "\n"


if __name__ == "__main__":
    print(pretty(report()), end="")
