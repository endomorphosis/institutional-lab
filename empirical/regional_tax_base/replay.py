"""Counterfactual tax-capacity routing with a fixed regional sharing pool."""
from fractions import Fraction as F
import json

MANUAL = "https://www.revenue.state.mn.us/sites/default/files/2025-09/manual-september-2025.pdf#page=302"
HOUSE = "https://www.house.mn.gov/hrd/pubs/fiscaldis.pdf#page=16"


def allocate(member_base, rate, weights):
    """Retained capacity plus a fixed weight times the pool for each member."""
    base, weights = tuple(map(F, member_base)), tuple(map(F, weights))
    rate = F(rate)
    if (len(base) != 3 or len(weights) != 3 or min(base + weights) < 0
            or not 0 <= rate <= 1 or sum(weights) != 1):
        raise ValueError("invalid base, pool rate, or three-member distribution weights")
    pool = rate * sum(base)
    return tuple((1-rate)*b + weight*pool for b, weight in zip(base, weights)), pool


def relocate(base, amount, destination, rate, weights):
    """Move eligible capacity away from member A; None means outside the pool."""
    weights = tuple(weights)
    base, amount = tuple(map(F, base)), F(amount)
    old, old_pool = allocate(base, rate, weights)
    if not 0 <= amount <= base[0] or (destination is not None and (type(destination) is not int or destination not in (1, 2))):
        raise ValueError("invalid amount or destination")
    new = list(base)
    new[0] -= amount
    if destination is not None:
        new[destination] += amount
    new_allocated, new_pool = allocate(new, rate, weights)
    return {"regional_pool_change": new_pool-old_pool,
            "allocated_member_capacity_change": tuple(a-b for a,b in zip(new_allocated, old)),
            "outside_capacity_change": amount if destination is None else F(0)}


def report():
    source = {
        "manual": MANUAL,
        "house_figure_C": HOUSE,
        "pool_share_of_eligible_growth": "2/5",
        "pay_2025_selected_county_shares_percent_rounded": {
            "Hennepin": [50, 37], "Scott": [5, 4], "Anoka": [9, 13], "Ramsey": [15, 21]},
        "share_columns": ["contribution share of pool", "distribution share of pool"],
    }
    cases = {}
    configs = [("unpooled_inside", 1, F(0)), ("unpooled_outside", None, F(0)),
               ("pooled_inside", 1, F(2,5)),
               ("pooled_outside", None, F(2,5))]
    weights = (F(3,8), F(1,8), F(1,2))
    for label, dest, rate in configs:
        s = relocate((500, 300, 200), 100, dest, rate, weights)
        loss = -s["allocated_member_capacity_change"][0]
        s["origin_loss_covers_synthetic_threshold_70"] = loss >= 70
        cases[label] = s
    return {
        "source_observations": source,
        "synthetic": {"eligible_capacity_reassigned": 100, "pool_weights": weights,
                      "rule_threshold": 70, "cases": cases},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True, default=str))
