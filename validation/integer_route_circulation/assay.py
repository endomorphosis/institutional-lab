"""Exact directional score bounds for a closed, balanced three-site cohort."""
import json
from fractions import Fraction


def _inputs(stocks, movers):
    stocks = tuple(stocks)
    if len(stocks) != 3 or any(type(n) is not int or n < 0 for n in stocks):
        raise ValueError("need three nonnegative integer stocks")
    if type(movers) is not int or not 0 <= movers <= min(stocks):
        raise ValueError("gross endpoint movers must be an integer between zero and the smallest stock")
    return stocks


def witness(stocks, movers, score):
    """Construct a whole-person table or reject an unattainable score."""
    a, b, c = _inputs(stocks, movers)
    if type(score) is not int or score % 3 or abs(score) > movers or (movers - abs(score)) % 2:
        raise ValueError("directional score violates three-cycle and reciprocal-pair counts")
    fwd, rev = max(score, 0) // 3, max(-score, 0) // 3
    swap = (movers - abs(score)) // 2
    return ((a - fwd - rev - swap, fwd + swap, rev),
            (rev + swap, b - fwd - rev - swap, fwd),
            (fwd, rev, c - fwd - rev))


def bounds(stocks, movers):
    """Sharp symmetric extrema and step size; None means impossible observations."""
    stocks = _inputs(stocks, movers)
    k = movers // 3
    k -= (movers - k) % 2
    if k < 0:
        return None
    upper = 3 * k
    return {"min": -upper, "max": upper, "step": 6,
            "min_witness": witness(stocks, movers, -upper),
            "max_witness": witness(stocks, movers, upper)}


def report():
    stocks = (10, 12, 15)
    cases = []
    for movers in (0, 1, 2, 3, 4, 5, 6, 7):
        integer = bounds(stocks, movers)
        cases.append({
            "gross_endpoint_movers": movers,
            "integer_directional_score": integer,
            "fractional_directional_score": {"min": -movers, "max": movers,
                                             "cycle_edge_mass_at_max": str(Fraction(movers, 3))},
            "synthetic_gain_1_weak_restraint_possible": {
                "integer": None if integer is None else integer["max"] >= 1,
                "fractional": movers >= 1,
            },
        })
    return {"scope": "synthetic fixed cohort and scores; each site's endpoint stocks agree",
            "sites": ("A", "B", "C"), "stocks": stocks, "cases": cases}


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True))
