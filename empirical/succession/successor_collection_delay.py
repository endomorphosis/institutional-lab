"""Matched-clock delay and conditional catch-up of post-office retained claims."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import json

from empirical.succession import successor_claim_persistence as prior

DELAYS = tuple(range(9))
MODES = ("forfeit_before_collection", "catch_up_if_still_eligible")
SAME_CLOCKS = (("same_or_next_year", 1), ("same_year", 0))


def delayed_exposure(hist, delay, discount):
    """Unit-share discounted periods, plus the number of first collection windows.

    Histogram keys are (fiscal index, age since departure), with age starting at
    one. Unpaid bins are either lost or paid together at the first open bin.
    Catch-up is possible only if the window reaches that first collection bin.
    """
    if type(delay) is not int or delay < 0 or not 0 < discount <= 1:
        raise ValueError("delay must be a nonnegative integer and discount in (0,1]")
    paid = arrears = F(0)
    reaching = 0
    for (t, age), count in hist.items():
        if not (1 <= age <= t + 1 and count >= 0):
            raise ValueError("invalid matched-clock exposure")
        if age > delay:
            bill = count * discount**t
            paid += bill
            if age == delay + 1:
                reaching += count
                arrears += delay * bill
    return paid, arrears, reaching


def sensitivity(case, records, terminal, tail, gain, gap):
    n, hist = prior.exposure_counts(records, terminal, prior.CAP, gap)
    bounds = [Counter(hist[0][i]) + Counter(hist[1][i]) for i in (0, 1)]
    start = tuple(map(prior._exact, case["cost_without_retention"]))
    for code, name in ((0, "other_code"), (1, "close_family")):
        fixed = tuple(delayed_exposure(h, 0, prior.DISCOUNT)[0] * tail/n for h in hist[code])
        if fixed != tuple(map(prior._exact, case["additional_cost_per_unit_share"][name])):
            raise ArithmeticError("zero-delay code exposure differs from matched coverage")
    reference = tuple(map(prior._exact, case["additional_cost_per_unit_share"]["all_observed_codes"]))
    cash = {}
    previous = dict.fromkeys(MODES, reference)
    for delay in DELAYS:
        rows = [delayed_exposure(h, delay, prior.DISCOUNT) for h in bounds]
        forfeited = tuple(paid*tail/n for paid, _, _ in rows)
        arrears = tuple(value*tail/n for _, value, _ in rows)
        caught = tuple(a+b for a, b in zip(forfeited, arrears, strict=True))
        if delay == 0 and (forfeited != reference or caught != reference):
            raise ArithmeticError("zero-delay policy does not reproduce reference")
        if any(not f <= a <= b for f, a, b in zip(forfeited, caught, reference, strict=True)):
            raise ArithmeticError("delayed policy exceeded immediate collection")
        cash[str(delay)] = dict(
            collection_windows=[k for _, _, k in rows],
            paired_catch_up_increment=[prior.SHARE*x for x in arrears],
            policies={},
        )
        for mode, slopes in zip(MODES, (forfeited, caught), strict=True):
            lo, hi = (base + prior.SHARE*slope for base, slope in zip(start, slopes, strict=True))
            if lo > hi or any(new > old for new, old in zip(slopes, previous[mode], strict=True)):
                raise ArithmeticError("nonmonotone endpoint under longer collection delay")
            previous[mode] = slopes
            cash[str(delay)]["policies"][mode] = dict(
                loss_minus_gain_bounds=[lo-gain, hi-gain],
                outcome=prior.outcome(lo, hi, gain),
                strict_restraint_break_even_share=(gain-start[0])/slopes[0] if slopes[0] else None,
            )
    return dict(accession_reigns=n, delays=cash)


def report():
    raw = (prior.HERE/"successor_stake_coverage_report.json").read_bytes()
    if sha256(raw).hexdigest() != prior.COVERAGE_SHA256:
        raise ValueError("matched coverage archive digest mismatch")
    old = json.loads(raw)
    for key, path in (("reign_extract_sha256", prior.REIGNS/"reigns.csv"),
                      ("terminal_extract_sha256", prior.TERMINALS/"terminal_codes.csv")):
        if sha256(path.read_bytes()).hexdigest() != old[key]:
            raise ValueError(f"{key} mismatch")
    rows = prior.load_extract()
    terminal = {key: kin for key, (_, kin) in prior.load_terminal().items()}
    gain, tail = prior._exact(old["immediate_gain"]), prior._exact(old["stationary_public_tail"])
    return dict(schema="institutional-lab/successor-collection-delay/v1",
                scope="historical clock endpoints with hypothetical collection terms, not observed arrears",
                coverage_archive_sha256=prior.COVERAGE_SHA256, fiscal_cap=prior.CAP,
                fiscal_discount=prior.DISCOUNT, nominal_share=prior.SHARE, gain=gain,
                cases={name: sensitivity(old["cases"]["45_bins_at_.99_"+name], rows, terminal,
                                         tail, gain, gap) for name, gap in SAME_CLOCKS})


if __name__ == "__main__":
    print(json.dumps(report(), default=str, sort_keys=True, indent=2))
