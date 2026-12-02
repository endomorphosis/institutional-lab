"""Joint collection delay and recurring extinction risk on frozen successor clocks."""

from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json

from empirical.succession import successor_claim_persistence as prior
from empirical.succession import successor_collection_delay as delay_prior

PROBES = ("0", ".99", ".995", "1")
# These reports establish the two zero-friction boundaries of this sensitivity.
DELAY_SHA = "b8c4ef4595bd20ff782eb758566da644348d3041297531573335ab63ff28d626"
SURVIVAL_SHA = "18fce71965c79806f7c427ba10bbd2aac449768e8653ddc82f0bac21a47ac759"


def pinned(name, digest):
    raw = (prior.HERE / name).read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"unexpected input digest: {name}")
    return json.loads(raw)


def cash_coefficients(histogram, delay, discount, tail, n):
    """At exponent age, collect regular bills and potentially arrears."""
    regular, arrears = ([F(0)] * prior.CAP for _ in range(2))
    scale = tail / n
    for (t, age), count in histogram.items():
        if not 1 <= age <= t < prior.CAP or count < 0:
            raise ValueError("invalid successor-period exposure")
        if age > delay:
            value = scale * count * discount**t
            regular[age] += value
            if age == delay + 1:
                arrears[age] += delay * value
    return tuple(regular), tuple(x + y for x, y in zip(regular, arrears, strict=True))


def sensitivity(coverage, delay_reference, survival_reference, records, terminal, tail, gain, gap):
    n, hist = prior.exposure_counts(records, terminal, prior.CAP, gap)
    bounds = [Counter(hist[0][i]) + Counter(hist[1][i]) for i in (0, 1)]
    start = tuple(map(prior._exact, coverage["cost_without_retention"]))
    retained = {}
    preceding = {}
    for d in delay_prior.DELAYS:
        coeff = tuple(zip(*(cash_coefficients(h, d, prior.DISCOUNT, tail, n) for h in bounds),
                          strict=True))
        policies = {}
        for mode, cs in zip(delay_prior.MODES, coeff, strict=True):
            def loss(p, endpoint):
                return start[endpoint] + prior.SHARE * prior.polynomial(cs[endpoint], p)

            thresholds = {
                "strict_restraint": prior.first_true_grid(lambda i: loss(F(i, prior.GRID), 0) > gain),
                "no_longer_strict_deviation": prior.first_true_grid(
                    lambda i: loss(F(i, prior.GRID), 1) >= gain),
            }
            probes = {}
            for label in PROBES:
                lo, hi = [loss(F(label), j) for j in (0, 1)]
                if lo > hi:
                    raise ArithmeticError("endpoint order reversed")
                margins = [lo - gain, hi - gain]
                if d and any(x > y for x, y in zip(margins, preceding[mode, label], strict=True)):
                    raise ArithmeticError("longer delay increased expected collection")
                preceding[mode, label] = margins
                probes[label] = dict(loss_minus_gain_bounds=margins,
                                     outcome=prior.outcome(lo, hi, gain))

            endpoint = delay_reference["delays"][str(d)]["policies"][mode]
            persistence = survival_reference["modes"]["per_period_survival"]
            if probes["1"]["loss_minus_gain_bounds"] != list(map(F, endpoint["loss_minus_gain_bounds"])):
                raise ArithmeticError("full survival does not reconcile with existing delay reference")
            if d == 0:
                if thresholds != persistence["grid_crossings"]:
                    raise ArithmeticError("zero delay frontier does not reconcile with existing survival reference")
                for label, row in probes.items():
                    if row["loss_minus_gain_bounds"] != list(map(
                        F, persistence["probes"][label]["loss_minus_gain_bounds"]
                    )):
                        raise ArithmeticError("zero delay probe does not reconcile")
            policies[mode] = dict(grid_crossings=thresholds, probes=probes)
        retained[str(d)] = policies
    frontiers = {}
    for mode, p in product(delay_prior.MODES, PROBES):
        passing = [d for d in delay_prior.DELAYS if retained[str(d)][mode]["probes"][p]["outcome"]
                   == "strict_restraint_for_all_completions"]
        frontiers.setdefault(mode, {})[p] = max(passing, default=None)
    return dict(accession_reigns=n, by_delay=retained, latest_tested_strict_delay=frontiers)


def report():
    basis = pinned("successor_stake_coverage_report.json", prior.COVERAGE_SHA256)
    delay_reference = pinned("successor_collection_delay_report.json", DELAY_SHA)
    survival_reference = pinned("successor_claim_persistence_report.json", SURVIVAL_SHA)
    for key, path in (("reign_extract_sha256", prior.REIGNS / "reigns.csv"),
                      ("terminal_extract_sha256", prior.TERMINALS / "terminal_codes.csv")):
        if sha256(path.read_bytes()).hexdigest() != basis[key]:
            raise ValueError(f"{key} mismatch")
    records = prior.load_extract()
    terminal = {key: kin for key, (_, kin) in prior.load_terminal().items()}
    gain, tail = map(prior._exact, (basis["immediate_gain"], basis["stationary_public_tail"]))
    return {
        "schema": "institutional-lab/successor-delay-survival/v1",
        "source_sha256": {"coverage": prior.COVERAGE_SHA256, "delay": DELAY_SHA,
                          "survival": SURVIVAL_SHA},
        "fiscal_cap": prior.CAP, "discount": prior.DISCOUNT, "retained_share": prior.SHARE,
        "immediate_gain": gain, "probability_grid": prior.GRID,
        "scope": "historical clock inputs; hypothetical payment and extinction; no empirical enforcement estimate",
        "survival_clock": "starts on departure; weight cash at collection date, including arrears",
        "cases": {
            name: sensitivity(basis["cases"]["45_bins_at_.99_" + name],
                              delay_reference["cases"][name], survival_reference["cases"][name],
                              records, terminal, tail, gain, gap)
            for name, gap in delay_prior.SAME_CLOCKS
        },
    }


def main():
    print(json.dumps(report(), default=str, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
