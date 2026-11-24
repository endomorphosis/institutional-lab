"""Exact bounds on an eligibility contrast at fixed composition.

Inputs are hypothetical bounded means and pre-existing stratum weights, not
observations from the gubernatorial benchmark.
"""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class SharpBounds:
    lower_effect: Fraction
    upper_effect: Fraction
    lower_eligible_rates: tuple[Fraction, Fraction]
    upper_eligible_rates: tuple[Fraction, Fraction]


def _proportion(value: int | Fraction, label: str) -> Fraction:
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise TypeError(f"{label} must be an exact integer or Fraction")
    q = Fraction(value)
    if not 0 <= q <= 1:
        raise ValueError(f"{label} must be in [0, 1]")
    return q


def fixed_roster_bounds(
    baseline_high_share: int | Fraction,
    eligible_high_share: int | Fraction,
    baseline_mean: int | Fraction,
    eligible_mean: int | Fraction,
) -> SharpBounds:
    """Bound the eligible mean reweighted to the baseline mix, minus baseline mean.

    Endpoint tuples contain hypothetical eligible (high, low) stratum means.
    Both strata must occur in the eligible roster. Bounds are sharp when their
    means are otherwise unrestricted in [0, 1]; this is not a sampling interval.
    """
    b = _proportion(baseline_high_share, "baseline high share")
    p = _proportion(eligible_high_share, "eligible high share")
    y0 = _proportion(baseline_mean, "baseline mean")
    t = _proportion(eligible_mean, "eligible mean")
    if p in (0, 1):
        raise ValueError("both strata must be present in the eligible roster")

    xmin = max(Fraction(0), t - (1 - p))
    xmax = min(p, t)

    def evaluate(x: Fraction) -> tuple[Fraction, tuple[Fraction, Fraction]]:
        high, low = x / p, (t - x) / (1 - p)
        return b * high + (1 - b) * low - y0, (high, low)

    lower_x, upper_x = (xmin, xmax) if b >= p else (xmax, xmin)
    lo, lo_rates = evaluate(lower_x)
    hi, hi_rates = evaluate(upper_x)
    return SharpBounds(lo, hi, lo_rates, hi_rates)
