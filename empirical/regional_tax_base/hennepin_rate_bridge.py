"""Bridge two observed payable-year ledgers without assigning causal effects."""

import json
from fractions import Fraction as F
from itertools import permutations

from empirical.regional_tax_base.hennepin_levy_calibration import (
    CITIES, COUNTY, SOURCES, City, accounting,
)
from empirical.regional_tax_base.same_roll_levy_bounds import _exact

EARLIER_SOURCES = {
    "capacity_2025": COUNTY + ("2025-tax-capacity-values-city-town.pdf"
                               "?hash=91D0D1606C9D9CF273C7D4347A67B692&rev=4dd76f6873f14c99a260d556a223ed40#page=1"),
    "levy_2025": COUNTY + ("2025-tax-levies-city.pdf"
                           "?hash=89A4D98C433185D3831B18168C1F9239&rev=414ea8b83c204884966872082e4efea1#page=1"),
    "rate_2024": COUNTY + ("2024-breakdown.pdf"
                           "?hash=E878D3AF089C356B1D932DC5DA3BCD4A&rev=24efa72447b54e0c8bf508e4460ae17a#page=1"),
}
EARLIER = (
    City("Minneapolis", 676567024, 85791662, F(497378465), 49463183,
         F(447915282), F(".57655"), F(".66206")),
    City("Bloomington", 186746035, 14625713, F(87876211), 5823959,
         F(82052252), F(".39820"), F(".43939")),
    City("Brooklyn Center", 33061195, 11035214, F("26371740.58"), 6264250,
         F("20107490.58"), F(".56766"), F(".60820")),
    City("Edina", 189264030, 5370822, F(58750854), 1525958,
         F(57224896), F(".28412"), F(".30236")),
)
FIELDS = ("local_capacity", "distribution_capacity", "certified_target", "prior_local_rate")


def bridge(before, after):
    """Input order: local base, distribution base, target, lagged rate."""
    b0, d0, t0, q0 = old = tuple(map(_exact, before))
    b1, d1, t1, q1 = new = tuple(map(_exact, after))
    if min(b0, b1) <= 0 or min(d0, d1, t0, t1, q0, q1) < 0:
        raise ValueError("invalid fiscal endpoint inputs")
    if max(d0, d1)*max(q0, q1) > min(t0, t1):
        raise ValueError("a mixed-vintage vertex would require a negative local levy")

    def implied(row):
        b, d, t, q = row
        return (t-q*d)/b

    r0, r1 = implied(old), implied(new)
    delta_d, delta_q = d1-d0, q1-q0
    dollars = {
        "certified_target": t1-t0,
        "distribution_capacity": -q0*delta_d,
        "prior_local_rate": -d0*delta_q,
        "distribution_rate_interaction": -delta_d*delta_q,
        "local_capacity": -r0*(b1-b0),
    }
    paths = []
    for order in permutations(range(4)):
        cur = list(old)
        r = r0
        effects = {}
        for ix in order:
            cur[ix] = new[ix]
            following = implied(cur)
            effects[FIELDS[ix]] = 10000*(following-r)
            r = following
        paths.append(effects)

    by_factor = {factor: [path[factor] for path in paths] for factor in FIELDS}
    other_total = [sum(v for k, v in path.items() if k != "certified_target") for path in paths]
    return {
        "modeled_old_rate": r0,
        "modeled_new_rate": r1,
        "modeled_change_bps": 10000*(r1-r0),
        "change_with_old_target_and_new_remaining_inputs_bps": 10000*(implied((b1, d1, t0, q1))-r0),
        "anchored_effect_dollars": dollars,
        "anchored_effect_basis_points": {k: 10000*v/b1 for k, v in dollars.items()},
        "all_order_count": len(paths),
        "effect_bps_ranges_across_update_orders": {
            k: (min(v), max(v)) for k, v in by_factor.items()
        },
        "average_effect_bps_across_update_orders": {
            k: sum(v)/len(v) for k, v in by_factor.items()
        },
        "all_non_target_effects_net_bps_range": (min(other_total), max(other_total)),
        "target_is_largest_absolute_single_effect_in_every_order": all(
            abs(p["certified_target"]) > max(abs(p[k]) for k in FIELDS if k != "certified_target")
            for p in paths
        ),
    }


def report():
    cities = {}
    for old, new in zip(EARLIER, CITIES, strict=True):
        if old.name != new.name or old.current_published_rate != new.prior_local_rate:
            raise ValueError("city or lag vintage mismatch")

        def inputs(c):
            return c.local_capacity, c.distribution_capacity, c.certified_levy, c.prior_local_rate

        comparisons = bridge(inputs(old), inputs(new))
        pub_delta = 10000*(new.current_published_rate-old.current_published_rate)
        cities[old.name] = {
            "payable_2025_replayed_ledger": accounting(old),
            "payable_2026_replayed_ledger": accounting(new),
            "published_city_rate_change_bps": pub_delta,
            "published_change_minus_unrounded_model_change_bps":
                pub_delta-comparisons["modeled_change_bps"],
            "rate_change_accounting": comparisons,
        }
    return {
        "scope": "Selected city ledgers; accounting decomposition, not causal or a forecast.",
        "sources_page_one_each": {**EARLIER_SOURCES, **SOURCES},
        "city_results": cities,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
