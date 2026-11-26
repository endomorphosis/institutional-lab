"""Exact fixed-pool rate spillover; keep proposed rate inputs separate."""
from fractions import Fraction as F
import json

RULE = "https://www.revisor.mn.gov/statutes/2026/cite/473F.08#stat.473F.08.5"
HOUSE = "https://www.house.mn.gov/hrd/pubs/fiscaldis.pdf#page=12"
COUNTY = ("https://www.anokacountymn.gov/DocumentCenter/View/44104/"
          "Combined-Tax-Rates-by-Unique-Taxing-Areapdf#page=2")


def reallocate(capacities, lagged_rates, moved, third_contribution):
    """Move distribution capacity A→B, without moving the contribution pool."""
    a, b, c = map(F, capacities)
    ra, rb, rc = map(F, lagged_rates)
    x, third = F(moved), F(third_contribution)
    pool = a + b + c
    if min(a, b, c, ra, rb, rc, x, third) < 0 or not pool or x > a or third > pool:
        raise ValueError("invalid fixed-pool experiment")
    before = a*ra + b*rb + c*rc
    after = (a-x)*ra + (b+x)*rb + c*rc
    return {
        "pooled_capacity": pool,
        "distribution_capacities_before": (a, b, c),
        "distribution_capacities_after": (a-x, b+x, c),
        "fixed_prior_local_rates": (ra, rb, rc),
        "areawide_levy_before": before,
        "areawide_levy_after": after,
        "regional_rate_before": before/pool,
        "regional_rate_after": after/pool,
        "third_locality_fixed_contribution_capacity": third,
        "third_locality_regional_charge_delta": third*(after-before)/pool,
    }


def parcel_slice(capacity, share, local_rate, regional_rate):
    """Only the modeled tax-capacity-based local and areawide charges."""
    base, share, local, regional = map(F, (capacity, share, local_rate, regional_rate))
    if not 0 <= share <= 1 or min(base, local, regional) < 0:
        raise ValueError("invalid parcel inputs")
    areawide, local_charge = base*share*regional, base*(1-share)*local
    return {"areawide_charge": areawide, "local_charge": local_charge,
            "all_local_reference_at_same_rates": base*local,
            "delta_vs_fixed_rate_reference": areawide+local_charge-base*local}


def report():
    examples = {}
    regional_percent = "138.273000"
    for name, uta, share, local_percent in (
        ("Ham Lake", "54011U", "0.367133", "67.453918"),
        ("Hilltop", "33013I", "0.352968", "171.521932"),
    ):
        examples[name] = {
            "unique_taxing_area": uta, "fiscal_disparities_ratio": share,
            "local_rate_percent_printed": local_percent,
            **parcel_slice(1000, share, F(local_percent)/100, F(regional_percent)/100),
        }
    return {
        "statutory_rate_rule": RULE,
        "synthetic_fixed_pool": reallocate((150, 50, 200), (".35", ".60", ".45"), 20, 40),
        "synthetic_equal_rate_negative_control":
            reallocate((150, 50, 200), (".35", ".35", ".45"), 20, 40),
        "hypothetical_house_research_not_actual_bill": {
            "source_steps_9_and_11": HOUSE,
            "areawide_rate_unrounded": F(400_000_000, 300_000_000),
            "areawide_rate_printed": "1.333",
            "charge_from_printed_rate": parcel_slice(5250, ".25", "1.100", "1.333"),
        },
        "proposed_pay_2027_rate_inputs_not_actual_bills": {
            "source": COUNTY, "regional_rate_percent_printed": regional_percent,
            "assumed_parcel_net_tax_capacity": 1000, "rows": examples,
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True, default=str))
