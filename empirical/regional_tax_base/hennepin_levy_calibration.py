"""Payable-2026 city levy replay and exact conditional rate-headroom bounds."""

import json
from dataclasses import dataclass
from fractions import Fraction as F

from empirical.regional_tax_base.same_roll_levy_bounds import _exact

COUNTY = ("https://www.hennepincounty.gov/-/media/Hennepin-Headless/Hennepin-Gov/services/"
          "property/property-taxes/taxing-district-information/")
SOURCES = {
    "capacity_2026": COUNTY + ("2026-tax-capacity-values-city-town.pdf"
                               "?hash=5533A24551F8D43A6C372E6B7C5472E3&rev=b857a243af0a40f780ab41e374f37c8d#page=1"),
    "levy_2026": COUNTY + ("2026-tax-levies-city.pdf"
                          "?hash=E645D4486838B65798150E3396B0638D&rev=05895be670a040d2911b79f5d6088a59#page=1"),
    "rate_2025": COUNTY + ("2025-property-tax-rate-breakdown.pdf"
                          "?hash=B3146CA697B902AAEF15448D606CEBB0&rev=36f0d2e6df31468e8bde4d108270e25c#page=1"),
    "rate_2026": COUNTY + ("2026-property-tax-rate-breakdown.pdf"
                          "?hash=D90E7FDC4F2A279F5B74BD15FD4ACCE8&rev=b7b60b29350947458a6e3fde09ab8cb0#page=1"),
    "apportionment_rule": "https://www.revisor.mn.gov/statutes/2026/cite/473F.08#stat.473F.08.3",
}


@dataclass(frozen=True)
class City:
    name: str
    local_capacity: int
    distribution_capacity: int
    certified_levy: F
    distribution_levy: int
    local_levy: F
    prior_local_rate: F
    current_published_rate: F


CITIES = (
    City("Minneapolis", 676965569, 87318359, F(537912733), 57809993,
         F(480102740), F(".66206"), F(".70922")),
    City("Bloomington", 185538909, 14939670, F("93995468.59"), 6564342,
         F("87431126.59"), F(".43939"), F(".47124")),
    City("Brooklyn Center", 32993262, 11128316, F(27633372), 6768242,
         F(20865130), F(".60820"), F(".63241")),
    City("Edina", 192305068, 5155942, F(63427673), 1558951,
         F(61868722), F(".30236"), F(".32173")),
)


def accounting(city):
    """Compare the lagged rate calculation and independently published rate."""
    shared = city.prior_local_rate * city.distribution_capacity
    nearest_dollar = (shared + F(1, 2)) // 1
    modeled_local = city.certified_levy - city.distribution_levy
    required_published_levy = city.local_levy / city.local_capacity
    rate_residual = city.current_published_rate - required_published_levy
    return {
        "local_capacity": city.local_capacity,
        "distribution_capacity": city.distribution_capacity,
        "certified_levy": city.certified_levy,
        "prior_local_rate": city.prior_local_rate,
        "distribution_levy_unrounded": shared,
        "distribution_levy_replayed_nearest_dollar": nearest_dollar,
        "distribution_levy_published": city.distribution_levy,
        "rounding_matches": nearest_dollar == city.distribution_levy,
        "local_levy_replayed": modeled_local,
        "local_levy_published": city.local_levy,
        "local_levy_matches": modeled_local == city.local_levy,
        "current_local_rate_implied_by_published_levy": required_published_levy,
        "current_local_rate_published": city.current_published_rate,
        "published_minus_implied_rate_bps": rate_residual * 10000,
        "published_rate_times_capacity_minus_local_levy": rate_residual * city.local_capacity,
    }


def stress(local, distribution, target, prior, local_fraction_lost,
           distribution_loss_fraction_bounds, extra_rate):
    """Compute sharp bounds for a fixed base loss and a closed loss envelope.

    Uses the unrounded apportionment model. The ceiling is the modeled
    no-shock rate plus extra_rate, not an observed limit.
    """
    b, d, t, r, x, a, z, bump = map(_exact, (
        local, distribution, target, prior, local_fraction_lost,
        *distribution_loss_fraction_bounds, extra_rate,
    ))
    if b <= 0 or min(d, t, r, bump) < 0 or not (0 <= x < 1 and 0 <= a <= z <= 1):
        raise ValueError("invalid fiscal parameters or loss bounds")
    shared = r*d
    if shared > t:
        raise ValueError("negative baseline local levy not modeled")
    reference = (t-shared)/b
    remaining = b*(1-x)
    ceiling = reference+bump
    required = tuple((t-shared*(1-y))/remaining for y in (a, z))
    gaps = tuple(max(0, (v-ceiling)*remaining) for v in required)
    if gaps[1] == 0:
        outcome = "always_funded"
    elif gaps[0] > 0:
        outcome = "always_short"
    else:
        outcome = "depends_on_distribution_loss"
    threshold = (ceiling*remaining + shared - t) / shared if shared else None
    return {
        "baseline_local_rate_unrounded_model": reference,
        "local_rate_ceiling": ceiling,
        "modeled_local_capacity_remaining": remaining,
        "required_rate_bounds": required,
        "required_extra_rate_bps_bounds": tuple((v-reference)*10000 for v in required),
        "levy_shortfall_bounds": gaps,
        "breakeven_distribution_loss_fraction_unclipped": threshold,
        "classification": outcome,
    }


def report():
    local_loss = F("0.01")
    dist_loss = F(0), F("0.08")
    bumps = F("0.005"), F("0.01")
    return {
        "sources_page_one_each": SOURCES,
        "scope": "Four selected payable-2026 city rows; stress exposures and ceilings are hypothetical.",
        "common_stress_local_fraction_lost": local_loss,
        "common_stress_distribution_loss_fraction_bounds": dist_loss,
        "city_rows": {
            city.name: {
                "accounting_replay": accounting(city),
                "synthetic_stress": {
                    f"{int(bump*10000)}_bps": stress(
                        city.local_capacity, city.distribution_capacity, city.certified_levy,
                        city.prior_local_rate, local_loss, dist_loss, bump,
                    ) for bump in bumps
                },
            } for city in CITIES
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
