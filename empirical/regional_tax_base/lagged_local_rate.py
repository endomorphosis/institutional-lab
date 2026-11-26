"""One-city local-rate feedback with exact rates and explicit input vintages."""
from fractions import Fraction as F
import json

RULE = "https://www.revisor.mn.gov/statutes/2026/cite/473F.08"
HOUSE = "https://www.house.mn.gov/hrd/pubs/fiscaldis.pdf#page=12"
CITY = ("https://mccmeetings.blob.core.usgovcloudapi.net/mplplainmn-pubu/"
        "MEET-Packet-1284ac9a02f94003825d6ea37c945ca7.pdf#page=4")


def path(levy, taxable, distribution_by_step, initial_rate):
    """Each entry in distribution_by_step is capacity, not distribution levy."""
    levy, taxable, current = map(F, (levy, taxable, initial_rate))
    if levy < 0 or taxable <= 0 or current < 0:
        raise ValueError("invalid initial inputs")
    rates = [current]
    for d in map(F, distribution_by_step):
        if d < 0:
            raise ValueError("distribution capacity must be nonnegative")
        current = (levy - d*current)/taxable
        rates.append(current)
        if current < 0:
            # First infeasible result is retained, never clipped or extrapolated.
            return {"rates": rates, "first_negative_step": len(rates)-1}
    return {"rates": rates, "first_negative_step": None}


def fixed_point(levy, taxable, distribution):
    levy, taxable, distribution = map(F, (levy, taxable, distribution))
    if levy < 0 or taxable <= 0 or distribution < 0:
        raise ValueError("invalid fixed-point inputs")
    return levy/(taxable+distribution)


def maple_plain():
    """Payable-year labels follow the city packet; 2026 is preliminary."""
    entries = (
        (2024, 3935068, 494523, 1754201, 194881, "45.322"),
        (2025, 3859140, 679937, 1886434, 186209, "53.480"),
        (2026, 3875618, 681330, 1997220, 186209, "56.695"),
    )
    return {
        year: {"gross_capacity": gross, "contribution_capacity": contribution,
               "taxable_capacity": gross-contribution, "levy_as_listed": levy,
               "distribution_levy": distribution_levy,
               "residual_levy": levy-distribution_levy,
               "city_rate_percent_printed": observed,
               "rate_percent_exact_replay": 100*F(levy-distribution_levy, gross-contribution)}
        for year, gross, contribution, levy, distribution_levy, observed in entries
    }


def report():
    levy, taxable, dist, initial = 8_000_000, 20_000_000, 3_600_000, F(".35")
    base = path(levy, taxable, [dist]*4, initial)
    one_year_shock = path(levy, taxable, [3_000_000]+[dist]*3, initial)
    return {
        "source_rule_subdivisions_3_and_4": RULE,
        "house_hypothetical_plus_frozen_input_extensions": {
            "source_steps_7_and_10": HOUSE,
            "levy": levy, "retained_capacity": taxable, "baseline_distribution_capacity": dist,
            "fixed_point": fixed_point(levy, taxable, dist),
            "baseline": base, "one_year_distribution_capacity_reduction": one_year_shock,
            "shock_minus_baseline_rate_path": [a-b for a,b in zip(one_year_shock["rates"],base["rates"])],
        },
        "synthetic_boundary_checks": {
            "equal_capacity_ratio": path(100, 100, [100]*4, "0.6"),
            "above_one_can_become_infeasible": path(100, 100, [150]*8, "0.5"),
        },
        "city_packet_static_rates_not_a_fitted_time_series": {
            "source": CITY, "preliminary_payable_years": [2026], "rows": maple_plain(),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True, default=str))
