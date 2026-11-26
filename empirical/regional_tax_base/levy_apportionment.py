"""Replay selected preliminary Minnesota levy rows, separate from collections."""
from fractions import Fraction
import json

RULE = "https://www.revisor.mn.gov/statutes/2026/cite/473F.08#stat.473F.08.3"
HOUSE = "https://www.house.mn.gov/hrd/pubs/fiscaldis.pdf#page=11"
TABLE = ("https://www.lmc.org/wp-content/uploads/documents/"
         "Fiscal-Disparities-Pay-2027-Table-VIII-Distribution-Levy-for-Metro-Cities.pdf#page=4")

# Dakota County Table VIII, municipal rows with 100% residential weight.
# Columns C, E (percent, not a fraction), and F respectively.
ROWS = {
    "Farmington": (5_561_377, "51.62847", 2_871_254),
    "Hampton City": (182_267, "51.59762", 94_045),
    "Hastings": (5_518_290, "60.13581", 3_318_468),
}


def split(certified, distribution_capacity, prior_rate):
    """Exact, unrounded accounting under clauses (a)-(b); rate as a fraction."""
    certified, capacity, rate = map(Fraction, (certified, distribution_capacity, prior_rate))
    if min(certified, capacity, rate) < 0:
        raise ValueError("levy inputs must be nonnegative")
    areawide = capacity * rate
    # The residual is signed, not silently clipped.
    return areawide, certified - areawide


def auditor_row(capacity, rate_percent, published):
    raw, _ = split(0, capacity, Fraction(rate_percent) / 100)
    return {
        "distribution_capacity_pay_2027": capacity,
        "local_rate_pay_2026_percent_printed": rate_percent,
        "distribution_levy_pay_2027_published": published,
        "product_from_printed_rate": raw,
        "product_minus_published_dollars": raw - published,
        "nearest_dollar_replay": int(raw + Fraction(1, 2)),
    }


def report():
    def pleasantville(capacity, rate):
        areawide, local = split(8_000_000, capacity, rate)
        return {"distribution_capacity": capacity, "rate_used": rate,
                "areawide_levy": areawide, "local_levy": local}
    return {
        "rule": RULE,
        "illustrative_house_research_not_observed": {
            "source_steps_7_and_10": HOUSE,
            "certified_levy_held_fixed": 8_000_000,
            "published_example": pleasantville(3_600_000, Fraction(35, 100)),
            "lower_distribution_capacity_counterfactual":
                pleasantville(3_000_000, Fraction(35, 100)),
            "wrong_rate_year_negative_control_not_a_forecast":
                pleasantville(3_600_000, Fraction(337, 1000)),
        },
        "auditor_preliminary_not_receipts": {
            "source": TABLE,
            "rows": {name: auditor_row(*inputs) for name, inputs in ROWS.items()},
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True, default=str))
