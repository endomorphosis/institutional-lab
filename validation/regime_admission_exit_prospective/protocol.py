"""Verify the admission-only prospective design without constructing any worlds."""

import argparse
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path

from validation.regime_capacity_exit_prospective import protocol as prior

DESIGN = Path(__file__).with_name("design.json")
PREFLIGHT = Path(__file__).with_name("preflight.json")
DESIGN_SHA256 = "1ab33ae30fb16ced173b4679357732e799631d23e73e34dbe5abe322b2d57a97"
PARENT = "428b8f0ce1693c892271c08831f13f8c76012159"
OLD_DESIGN = "validation/regime_capacity_exit_prospective/design.json"
EXTRA_PINS = {
    OLD_DESIGN,
    "validation/regime_capacity_exit_prospective/protocol.py",
    "validation/regime_capacity_exit_prospective/execute.py",
    "institutional_lab/migration_admission_ceiling.py",
}
OPENING_FIELDS = (*prior.OPENING_FIELDS, "configured_admission_ceiling")
KEY_FIELDS = ("environment", "seed", "placement", "admission_policy_ceiling", "exit_enabled")
REJECTIONS = {
    "admission:capacity": "physical_capacity_rejected_requests",
    "admission:policy_capacity": "policy_capacity_rejected_requests",
}


def load_design():
    design = prior.parse(prior._pin(DESIGN, {"sha256": DESIGN_SHA256}))
    pins = design["pinned_prior_protocol_and_runtime"]
    if set(pins) != EXTRA_PINS:
        raise ValueError("new subclass and prior protocol/runner pins required")
    for name, receipt in pins.items():
        prior._pin(prior.ROOT / name, receipt)
    old = prior._load()  # Also checks the pinned prior engine and seed sources, never runs an arm.
    prefix = "institutional-lab/admission-only-exit/v1:"
    derived = [int.from_bytes(sha256((prefix + str(i)).encode("ascii")).digest()[:4], "big")
               for i in range(4)]
    checked_seeds = {OLD_DESIGN: old["seeds"], **old["checked_reference_seeds"]}
    if (design["schema"] != "institutional-lab/admission-only-exit-design/v1"
            or design["parent"] != PARENT or design["seed_prefix_utf8"] != prefix
            or design["seed_indices"] != list(range(4))
            or design["seeds"] != derived or len(set(derived)) != 4
            or design["checked_reference_seeds"] != checked_seeds
            or set(derived) & {seed for row in checked_seeds.values() for seed in row}
            or design["physical_group_capacity"] != 36
            or design["admission_policy_ceilings"] != [32, 36]
            or design["exit_enabled"] != [False, True]
            or design["environments"] != ["abundant", "constrained"]
            or design["placements"] != list(map(list, permutations(design["roles"])))
            or design["fixed_settings"]["conflict_enabled"] is not False
            or design["measurements"]["capacity_rejection_reason_map"] != REJECTIONS
            or any(design[k] != old[k] for k in ("environments", "roles", "placements", "ticks",
                                                 "fixed_settings", "founders_per_opening_origin"))):
        raise ValueError("frozen design or seed cross-check differs")
    return design


def world_keys(design):
    return tuple(product(design["environments"], design["seeds"],
                         map(tuple, design["placements"]), design["admission_policy_ceilings"],
                         design["exit_enabled"]))


def opening_digest(opening, key, design):
    """Validate assigned fields, then omit only the prescribed treatment labels."""
    prior._fields(opening, OPENING_FIELDS, "admission-only opening projection")
    if (type(key) is not tuple or len(key) != 5 or type(key[1]) is not int
            or type(key[3]) is not int or type(key[4]) is not bool or key not in world_keys(design)):
        raise ValueError("opening arm is not in the frozen plan")
    env, _, placement, ceiling, exit_enabled = key
    config, sites = opening["config"], opening["sites"]
    if (type(config) is not dict or config.get("group_capacity") != design["physical_group_capacity"]
            or type(config.get("group_capacity")) is not int
            or config.get("exit_enabled") is not exit_enabled
            or config.get("environment") != env or config.get("horizon") != design["ticks"]
            or any(k not in config or type(config[k]) is not type(v) or config[k] != v
                   for k, v in design["fixed_settings"].items())
            or type(opening["configured_admission_ceiling"]) is not int
            or opening["configured_admission_ceiling"] != ceiling):
        raise ValueError("opening policy or physical config does not match the arm")
    if (type(sites) is not list or len(sites) != 3
            or any(type(site) is not dict or site.get("regime") != role
                   or site.get("initial_regime") != role for site, role in zip(sites, placement, strict=True))):
        raise ValueError("opening site rules do not match the arm")
    comparable = {k: v for k, v in opening.items() if k != "configured_admission_ceiling"}
    comparable.update(
        config={k: v for k, v in config.items() if k != "exit_enabled"},
        sites=[{k: v for k, v in site.items() if k not in ("regime", "initial_regime")} for site in sites],
    )
    return sha256(json.dumps(comparable, sort_keys=True, allow_nan=False).encode("utf-8")).hexdigest()


def preflight():
    design = load_design()
    keys = world_keys(design)
    order = [[env, seed, list(place), ceiling, gate] for env, seed, place, ceiling, gate in keys]
    return {
        "schema": "institutional-lab/admission-only-exit-preflight/v1",
        "status": "protocol_frozen_no_worlds_run",
        "design_sha256": DESIGN_SHA256,
        "parent": design["parent"],
        "key_fields": list(KEY_FIELDS),
        "key_plan_sha256": sha256(prior._pretty(order)).hexdigest(),
        "planned_worlds": len(keys),
        "planned_blocks": len(design["seeds"]) * len(design["environments"]),
        "worlds_per_block": len(design["placements"]) * 4,
        "seeds": design["seeds"],
        "physical_group_capacity": design["physical_group_capacity"],
        "admission_policy_ceilings": design["admission_policy_ceilings"],
        "founders_per_origin_per_world": design["founders_per_opening_origin"],
        "ticks": design["ticks"],
        "exit_enabled": design["exit_enabled"],
        "separate_rejections": REJECTIONS,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="also verify the retained preflight bytes")
    data = prior._pretty(preflight())
    if parser.parse_args().check and data != PREFLIGHT.read_bytes():
        raise ValueError("retained preflight differs")
    print(data.decode("utf-8"), end="")


if __name__ == "__main__":
    main()
