"""A bounded finance response to a fiscal-capacity loss, not a statutory rate cap."""
from fractions import Fraction as F
import json

RULE = "https://www.revisor.mn.gov/statutes/2026/cite/473F.08"
HOUSE = "https://www.house.mn.gov/hrd/pubs/fiscaldis.pdf#page=12"


def finance(target, retained, distribution, prior_rate, ceiling_rate, reserve=0):
    """Use at most target levy, then unrestricted reserves; don't assume cash receipts."""
    target, retained, distribution, prior, cap, reserve = map(
        F, (target, retained, distribution, prior_rate, ceiling_rate, reserve))
    if min(target, distribution, prior, cap, reserve) < 0 or retained <= 0:
        raise ValueError("invalid levy-ceiling inputs")
    shared = distribution*prior
    if shared > target:
        raise ValueError("shared levy exceeds target; negative local levy not modeled")
    required = (target-shared)/retained
    applied = min(required, cap)
    limit = cap*retained+shared
    supported = shared+applied*retained
    gap = target-supported
    draw = min(reserve, gap)
    return {
        "target_levy": target, "retained_taxable_capacity": retained,
        "distribution_capacity": distribution, "lagged_local_rate": prior,
        "hypothetical_rate_ceiling": cap, "areawide_levy": shared,
        "local_rate_needed_for_target": required, "modeled_local_rate": applied,
        "levy_ceiling_from_rate_constraint": limit, "signed_headroom": limit-target,
        "levy_supported": supported, "levy_funding_gap": gap,
        "available_reserves": reserve, "reserve_draw": draw,
        "reserves_left": reserve-draw, "unfunded_after_reserves": gap-draw,
    }


def report():
    def trial(base, dist, reserve=0, cap=".35"):
        return finance(8_000_000, base, dist, ".35", cap, reserve)
    depleted = trial(19_800_000, 3_000_000, 30_000)
    return {
        "underlying_apportionment_and_rate_rule_not_a_legal_cap": RULE,
        "illustrative_inputs_from_house_research": {
            "source_steps_7_and_10": HOUSE, "requested_levy": 8_000_000,
            "initial_local_capacity": 20_000_000, "initial_distribution_capacity": 3_600_000,
            "preceding_city_rate": F(".35"), "published_local_rate": F(".337"),
        },
        "synthetic_ceiling_and_capacity_shocks": {
            "baseline": trial(20_000_000, 3_600_000),
            "only_distribution_loss": trial(20_000_000, 3_000_000),
            "combined_loss_at_exact_ceiling": trial(F(139_000_000, 7), 3_000_000),
            "combined_loss_looser_cap": trial(19_800_000, 3_000_000, cap=".36"),
            "combined_loss_no_reserve": trial(19_800_000, 3_000_000),
            "combined_loss_covered_by_reserve": depleted,
            # Repeated identical inputs with no replenishment, not a rate-vintage forecast.
            "identical_gap_after_prior_reserve_draw": trial(
                19_800_000, 3_000_000, depleted["reserves_left"]),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True, default=str))
