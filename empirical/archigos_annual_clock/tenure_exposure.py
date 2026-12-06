"""Sharp five-payment exposure bounds from two frozen leadership-clock margins."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

from .attribution import FORECASTS, FORECASTS_SHA

DISCOUNTS = (F(9, 10), F(19, 20), F(1))
EXAMPLE_GAIN = F(3, 2)


def payout(continuation, discount):
    return sum(p * discount**year for year, p in enumerate(continuation, 1))


def two_horizon_bounds(s1, s5, discount):
    """All compatible nonincreasing five-anniversary continuation sequences."""
    if any(type(x) not in (F, int) for x in (s1, s5, discount)):
        raise ValueError("exact inputs required")
    s1, s5, discount = map(F, (s1, s5, discount))
    if not 0 <= s5 <= s1 <= 1 or not 0 <= discount <= 1:
        raise ValueError("invalid continuation margins or discount")
    low = [s1, s5, s5, s5, s5]
    high = [s1, s1, s1, s1, s5]
    return dict(lower=payout(low, discount), upper=payout(high, discount),
                lower_witness=low, upper_witness=high)


def classify(lo, hi, gain):
    """Strict sign of extraction minus restraint = gain less foregone interest."""
    if gain < lo:
        return "strict_restraint_for_all_paths"
    if gain > hi:
        return "strict_extraction_for_all_paths"
    if lo == hi == gain:
        return "tie_for_all_paths"
    if gain == lo:
        return "weak_restraint_with_tie"
    if gain == hi:
        return "weak_extraction_with_tie"
    return "both_strict_signs_feasible"


def evaluate(path=FORECASTS):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != FORECASTS_SHA:
        raise ValueError("frozen annual clock forecast hash mismatch")
    source = json.loads(raw)
    rows = {}
    for entry, models in source["laws"].items():
        fitted = models["two_horizon"]
        s1, s5 = (F(fitted[key]["continuing"]) for key in ("one_year", "five_year"))
        constant = models["constant_annual"]
        if (F(constant["one_year"]["continuing"]) != s1
                or F(constant["five_year"]["continuing"]) != s1**5):
            raise ValueError("constant annual continuation does not match frozen baseline")
        scenarios = []
        for d in DISCOUNTS:
            bounds = two_horizon_bounds(s1, s5, d)
            base = payout([s1**year for year in range(1, 6)], d)
            lo, hi = bounds["lower"], bounds["upper"]
            scenarios.append(dict(
                discount=d, constant_annual_pv=base, two_horizon_pv=bounds,
                constant_gain_example=classify(base, base, EXAMPLE_GAIN),
                bounded_gain_example=classify(lo, hi, EXAMPLE_GAIN),
                open_gain_interval_constant_extracts_all_compatible_paths_restrain=(
                    [base, lo] if base < lo else None),
                open_gain_interval_constant_restrains_all_compatible_paths_extract=(
                    [hi, base] if base > hi else None)))
        rows[entry] = dict(one_year_continuation=s1, five_year_continuation=s5,
                           scenarios=scenarios)
    return dict(schema="institutional-lab/archigos-tenure-exposure/v1",
                forecast_sha256=FORECASTS_SHA, example_immediate_gain=EXAMPLE_GAIN, rows=rows,
                scope="Stipulated net incumbent exposure, not an observed payment, actual political "
                      "choice, transferable regime parameter or cause of leader turnover.")


if __name__ == "__main__":
    print(json.dumps(evaluate(), sort_keys=True, indent=2, default=str))
