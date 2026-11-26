"""Historical floor and prior-year denominator for regional tax capacity."""
from fractions import Fraction as F
import json

RATE = F(2, 5)
WEIGHTS = (F(3, 8), F(1, 8), F(1, 2))
RULE = "https://www.revisor.mn.gov/statutes/2026/cite/473F.06"
POOL = "https://www.revisor.mn.gov/statutes/2026/cite/473F.07"
AUDITOR = ("https://www.lmc.org/wp-content/uploads/documents/"
           "Fiscal-Disparities-Pay-2026-Table-V-Contribution-Tax-Capacity-for-Metro-Cities.pdf#page=6")


def allocate(capacity, historical):
    """One frozen assessment with three illustrative distribution weights."""
    if len(capacity) != 3 or len(historical) != 3 or min(*capacity, *historical) < 0:
        raise ValueError("expected three nonnegative capacities and historical bases")
    contributions = tuple(RATE * max(n-b, 0) for n, b in zip(capacity, historical))
    pool = sum(contributions)
    return pool, tuple(n-c+share*pool for n, c, share in zip(capacity, contributions, WEIGHTS))


def matched(shortfall, *, amount=100, outside=False):
    """Only recipient's starting distance below its base varies."""
    if (type(shortfall) is not int or shortfall < 0
            or type(amount) is not int or amount < 0
            or type(outside) is not bool):
        raise ValueError("nonnegative integer shortfall and movement required")
    before = (500+amount, 300, 200)
    historical = (500, 300+shortfall, 150)
    after = (500, 300 if outside else 300+amount, 200)
    p0, old = allocate(before, historical)
    p1, now = allocate(after, historical)
    changes = tuple(a-b for a,b in zip(now, old))
    return {
        "pool_change": p1-p0,
        "allocated_member_capacity_change": changes,
        "combined_inside_change": sum(changes),
        "outside_capacity_change": amount if outside else 0,
        "origin_loss_meets_70": -changes[0] >= 70,
    }


def auditor_replay():
    previous, base, reported, current = 5507522, 40931, 2186636, 3731374
    growth = previous-base
    exact = RATE*growth
    return {
        "source": AUDITOR, "jurisdiction": "White Bear Town, Ramsey County",
        "taxes_payable_year": 2026, "adjusted_previous_year_capacity": previous,
        "adjusted_historical_capacity": base, "growth": growth,
        "exact_before_rounding": exact, "reported_initial_contribution": reported,
        "nearest_dollar_matches": int(exact+F(1,2)) == reported,
        "current_year_capacity": current, "reported_fraction_of_current": F(reported,current),
    }


def report():
    return {
        "law_sources": [RULE, POOL], "observed_auditor_replay": auditor_replay(),
        "synthetic": {"amount": 100, "weights": WEIGHTS, "sharing_rate": RATE,
                      "within_region_by_recipient_shortfall": {
                          str(d): matched(d) for d in (0,50,66,67,100,150)},
                      "outside_comparator": matched(100, outside=True)},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True, default=str))
