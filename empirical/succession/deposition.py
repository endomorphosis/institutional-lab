"""Table 1 descriptive benchmark; not a duration estimate or a regime ranking."""

from dataclasses import dataclass
from enum import Enum
from fractions import Fraction
import json


SOURCE = {
    "doi": "10.1017/S000305541400015X",
    "publisher": "https://doi.org/10.1017/S000305541400015X",
    "text": "https://gup.ub.gu.se/file/135245",
    "anchor": "Kokkonen & Sundell (2014), Table 1 and Estimation Strategy, printed p. 445",
    "population": "European monarchs in 42 states, 1000–1800 (main descriptive sample)",
}
ORDERS = ("primogeniture", "elective_monarchy", "agnatic_seniority")
MAIN_N = dict(zip(ORDERS, (451, 386, 124)))
DISPLAYED = {
    "authors": dict(zip(ORDERS, (16, 49, 57))),
    "dynasties_of_the_world": dict(zip(ORDERS, (8, 21, 43))),
}
MEAN_TENURE = dict(zip(ORDERS, map(Fraction, ("21.6", "12.4", "9.1"))))


class RecordedEnd(Enum):
    DEPOSITION = "coded deposition under the declared coding"
    NON_DEPOSITION = "observed reign end not coded as deposition"
    RIGHT_CENSORED = "follow-up stopped without observing a reign end"


@dataclass(frozen=True)
class Reign:
    duration: int
    end: RecordedEnd

    def __post_init__(self):
        if type(self.duration) is not int or self.duration <= 0:
            raise ValueError("positive integer durations in a common clock required")
        if not isinstance(self.end, RecordedEnd):
            raise TypeError("explicit recorded end required")


def display_band(percent):
    """Closed whole-percent rounding band (include ties conservatively)."""
    if type(percent) is not int or not 0 <= percent <= 100:
        raise ValueError("whole percentage from 0 to 100 required")
    return Fraction(max(0, 2 * percent - 1), 200), Fraction(min(200, 2 * percent + 1), 200)


def compatible_counts(n, percent):
    """Integer extrema conditional on n and ordinary nearest-percent rounding."""
    if type(n) is not int or n <= 0:
        raise ValueError("positive integer denominator required")
    lo, hi = display_band(percent)
    a, b = lo * n, hi * n
    low = -(-a.numerator // a.denominator)
    high = b.numerator // b.denominator
    if low > high:
        raise ValueError("no integer count is compatible with this display and denominator")
    return low, high


def _contrast(a, b):
    """Sharp bounds on b minus a given only independently bounded marginals."""
    return b[0] - a[1], b[1] - a[0]


def describe_candidate(reigns, *, horizon):
    """Describe recorded outcomes, not latent risks or a cause-specific hazard."""
    reigns = tuple(reigns)
    if not reigns or not all(isinstance(r, Reign) for r in reigns):
        raise ValueError("nonempty sequence of typed reigns required")
    if type(horizon) is not int or horizon <= 0:
        raise ValueError("positive integer horizon in the reign clock required")
    n = len(reigns)
    dep = sum(r.end is RecordedEnd.DEPOSITION for r in reigns)
    early = sum(r.end is RecordedEnd.DEPOSITION and r.duration <= horizon for r in reigns)
    unknown_early = sum(r.end is RecordedEnd.RIGHT_CENSORED and r.duration < horizon for r in reigns)
    unknown_ever = sum(r.end is RecordedEnd.RIGHT_CENSORED for r in reigns)
    return {
        "reigns": n,
        "mean_observed_tenure": Fraction(sum(r.duration for r in reigns), n),
        "recorded_deposition_share": Fraction(dep, n),
        "recorded_deposition_by_horizon_share": Fraction(early, n),
        "horizon_deposition_completion_bounds": (Fraction(early, n), Fraction(early + unknown_early, n)),
        "eventual_deposition_completion_bounds": (Fraction(dep, n), Fraction(dep + unknown_ever, n)),
    }


def evaluate():
    authors_counts = {order: compatible_counts(MAIN_N[order], DISPLAYED["authors"][order])
                      for order in ORDERS}
    authors_bands = {order: tuple(Fraction(k, MAIN_N[order]) for k in authors_counts[order])
                     for order in ORDERS}
    bands = {"authors": authors_bands, "dynasties_of_the_world": {
        order: display_band(DISPLAYED["dynasties_of_the_world"][order]) for order in ORDERS}}
    contrasts = {coding: {order: _contrast(values[ORDERS[0]], values[order])
                          for order in ORDERS[1:]} for coding, values in bands.items()}
    dep, other = RecordedEnd.DEPOSITION, RecordedEnd.NON_DEPOSITION
    return {
        "source": SOURCE,
        "main_sample_sizes": MAIN_N,
        "displayed_percent": DISPLAYED,
        "displayed_mean_tenure_years": MEAN_TENURE,
        "authors_count_bounds_conditional_on_rounding": authors_counts,
        "dow_denominators_not_inferred": True,
        "descriptive_share_bounds": bands,
        "alternative_minus_primogeniture_share_bounds": contrasts,
        "rank_holds_in_both_displayed_codings": all(
            lower > 0 for values in contrasts.values() for lower, _ in values.values()),
        "same_aggregate_timing_witness": {
            "horizon": 5,
            "early": describe_candidate((Reign(2, dep), Reign(10, other)), horizon=5),
            "late": describe_candidate((Reign(2, other), Reign(10, dep)), horizon=5),
        },
        "does_not_estimate": [
            "cause-specific hazard", "fixed-horizon historical deposition risk",
            "causal effect of succession rules", "successor behavior or kin preference",
            "shareholder removal or resident welfare in Yarvin-style jurisdictions",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True, default=str))
