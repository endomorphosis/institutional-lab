"""Matched three-jurisdiction exit and oversight, with separate resident losses."""

import json
from fractions import Fraction as F

from empirical.v23.ingest import verify
from institutional_lab.empirical_exit_game import evaluate_scenario, load_capacity_profile, scenario

WORLDS = {"tight": (50, 50), "roomy": (200, 200)}
GAIN = 500
PENALTY = 1000
DETECTION = F(4, 5)
MONITOR_COST = 20
ACTION_COST = 25


def enforcement(implementation, budget):
    """Committed cost to run monitoring, then a reserved cost per implementation."""
    if type(implementation) not in (int, F) or not 0 <= implementation <= 1:
        raise ValueError("implementation must be an exact probability")
    if type(budget) is not int or budget < 0:
        raise ValueError("budget must be a nonnegative integer")
    monitoring = MONITOR_COST if budget >= MONITOR_COST else 0
    detection = DETECTION if monitoring else F(0)
    implemented = detection*implementation if budget >= MONITOR_COST+ACTION_COST else F(0)
    return {
        "detection": detection,
        "implemented_if_extraction": implemented,
        "private_expected_penalty": implemented*PENALTY,
        "fixed_monitoring_cost": monitoring,
        "expected_response_cost_if_extraction": implemented*ACTION_COST,
    }


def build_world(profile, name, slots):
    cfg = scenario(name, slots_b=slots[0], slots_c=slots[1], gain=GAIN)
    base = evaluate_scenario(profile, cfg)
    if base["low_action_demands_exit"] or not base["high_action_demands_exit"]:
        raise ValueError("matched design needs demand only following extraction")
    lo, hi = map(F, base["high_departure_mass"])
    if lo != hi:
        raise ValueError("quotas must identify realized high-action departure mass")
    n = cfg["adult_equivalent_mass"]
    affordable = [n*F(base["affordability_capacity"][k])
                  for k in ("lower_share_fraction", "upper_share_fraction")]
    stay_loss = cfg["origin_low_utility"]-cfg["origin_high_utility"]
    move_loss = cfg["origin_low_utility"]-(cfg["outside_b_utility"]-cfg["moving_cost_usd"])
    return {
        "mass": n,
        "departures_if_extraction": lo,
        "destination_masses_if_extraction": {j: F(v[0])
            for j, v in base["joint_destination_allocation_mass"]["high"].items()},
        "capacity_denied_if_extraction": [max(F(0), a-lo) for a in affordable],
        "liquidity_excluded_if_extraction": [n-a for a in reversed(affordable)],
        "resident_loss_if_extraction": (n-lo)*stay_loss+lo*move_loss,
        "owner_loss_if_extraction": lo*cfg["net_owner_pv_per_adult"],
        "survey_capacity_share_bounds": [a/n for a in affordable],
    }


def compare(worlds, *, implementation=None, budget=MONITOR_COST+ACTION_COST):
    if set(worlds) != set(WORLDS) or (
            implementation is not None and set(implementation) != set(worlds)):
        raise ValueError("both matched states required")
    details = {}
    for name, world in worlds.items():
        audit = enforcement(implementation[name], budget) if implementation is not None else None
        consequence = (audit["private_expected_penalty"] if audit
                       else world["owner_loss_if_extraction"])
        margin = GAIN-consequence
        if not margin:
            raise ValueError("this strict witness does not select a best response at a tie")
        extract = margin > 0
        details[name] = {
            "executive_choice": "extract" if extract else "restrain",
            "private_consequence_if_extraction": consequence,
            "extraction_advantage": margin,
            "resident_loss": world["resident_loss_if_extraction"] if extract else F(0),
            "departures": world["departures_if_extraction"] if extract else F(0),
            "capacity_denied": world["capacity_denied_if_extraction"] if extract else [F(0), F(0)],
            "liquidity_excluded": world["liquidity_excluded_if_extraction"] if extract else [F(0), F(0)],
            "audit": audit,
            "resource_cost": (audit["fixed_monitoring_cost"]+
                              extract*audit["expected_response_cost_if_extraction"]) if audit else F(0),
        }

    def avg(key):
        return F(sum(x[key] for x in details.values()), 2)

    return {
        "worlds": details,
        "mean_private_consequence_if_extraction": avg("private_consequence_if_extraction"),
        "extraction_probability": F(sum(x["executive_choice"] == "extract" for x in details.values()), 2),
        "mean_resident_loss": avg("resident_loss"),
        "mean_resident_loss_per_origin_adult": avg("resident_loss")/worlds["tight"]["mass"],
        "mean_departure_mass": avg("departures"),
        "mean_capacity_denied_bounds": [F(sum(x["capacity_denied"][i] for x in details.values()), 2)
                                        for i in range(2)],
        "mean_oversight_resource_cost": avg("resource_cost"),
    }


def report():
    verify()
    profile = load_capacity_profile()
    worlds = {k: build_world(profile, k, slots) for k, slots in WORLDS.items()}
    same = {"tight": F(1, 4), "roomy": F(1)}
    reverse = dict(zip(WORLDS, reversed(tuple(same.values()))))
    result = {
        "residual_ownership": compare(worlds),
        "same_state_oversight": compare(worlds, implementation=same),
        "swapped_oversight": compare(worlds, implementation=reverse),
        "swapped_oversight_budget_shortfall": compare(worlds, implementation=reverse, budget=44),
    }
    return {
        "scope": "Conditional matched mechanism test; not a regime comparison or calibration.",
        "gain": GAIN, "nominal_penalty": PENALTY,
        "monitoring_commitment_cost": MONITOR_COST, "per_implementation_cost": ACTION_COST,
        "matched_oversight_budget": MONITOR_COST+ACTION_COST, "shortfall_budget": 44,
        "matched_worlds": worlds, "arms": result,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
