"""Verify the fixed-total site admission design without constructing any worlds."""

import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path

from validation.regime_admission_exit_prospective import protocol as prior
from validation.regime_capacity_exit_prospective import protocol as base

DESIGN = Path(__file__).with_name("design.json")
PREFLIGHT = Path(__file__).with_name("preflight.json")
DESIGN_SHA256 = "93f67030a948743aee72c7ff7ae27c0c2f620067fb15ac687e264adec8f92389"
PARENT = "5d237cb40786301171021bc9f67deb7b8768e30b"
PREVIOUS = "validation/regime_admission_exit_prospective"
PIN_PATHS = {
    "institutional_lab/migration_destination_admission.py",
    *(f"{PREVIOUS}/{name}" for name in ("design.json", "preflight.json", "protocol.py", "execute.py",
                                        "score.py", "founder_paths.py")),
}
PREFIX = "institutional-lab/ordered-receiving-site-exit/v1:"
VECTORS = ((32, 32, 32), (36, 30, 30), (30, 36, 30), (30, 30, 36))
KEY_FIELDS = ("environment", "seed", "placement", "destination_admission_ceilings", "exit_enabled")
VECTOR_FIELD = "configured_destination_admission_ceilings"
OPENING_FIELDS = (*base.OPENING_FIELDS, VECTOR_FIELD)


def load_design():
    design = base.parse(base._pin(DESIGN, {"sha256": DESIGN_SHA256}))
    pins = design["pinned_prior_protocol_and_runtime"]
    if set(pins) != PIN_PATHS:
        raise ValueError("destination adapter and prior experiment references must be pinned")
    for name, pin in pins.items():
        base._pin(base.ROOT / name, pin)
    old = prior.load_design()  # Verifies the inherited engine/seed pins, no engine import.
    checked = {**old["checked_reference_seeds"], f"{PREVIOUS}/design.json": old["seeds"]}
    seeds = [int.from_bytes(sha256((PREFIX + str(i)).encode("ascii")).digest()[:4], "big")
             for i in range(4)]
    if (design["parent"] != PARENT or design["schema"] != "institutional-lab/ordered-receiving-site-exit-design/v1"
            or design["seed_prefix_utf8"] != PREFIX or design["seed_indices"] != list(range(4))
            or design["seeds"] != seeds or len(set(seeds)) != 4
            or design["checked_reference_seeds"] != checked or bool(set(seeds) & set(sum(checked.values(), [])))
            or design["site_admission_ceilings"] != list(map(list, VECTORS))
            or design["physical_group_capacity"] != 36
            or design["exit_enabled"] != [False, True]
            or design["placements"] != list(map(list, permutations(design["roles"])))
            or any(design[k] != old[k] for k in ("environments", "roles", "placements", "ticks",
                                                 "fixed_settings", "founders_per_opening_origin"))):
        raise ValueError("frozen design, rules, or seed cross-check differs")
    return design


def world_keys(design):
    return tuple(product(design["environments"], design["seeds"], map(tuple, design["placements"]),
                         map(tuple, design["site_admission_ceilings"]), design["exit_enabled"]))


def opening_digest(opening, key, design):
    """Check assigned fields, then hash a projection that retains physical capacity."""
    base._fields(opening, OPENING_FIELDS, "destination admission opening")
    if (type(key) is not tuple or len(key) != 5 or type(key[1]) is not int
            or type(key[3]) is not tuple or any(type(v) is not int for v in key[3])
            or type(key[4]) is not bool or key not in world_keys(design)):
        raise ValueError("opening key is not in the frozen plan")
    env, _, placement, vector, gate = key
    config, sites, actual = opening["config"], opening["sites"], opening[VECTOR_FIELD]
    if (type(config) is not dict or config.get("environment") != env
            or type(config.get("group_capacity")) is not int
            or config["group_capacity"] != design["physical_group_capacity"]
            or type(config.get("horizon")) is not int or config["horizon"] != design["ticks"]
            or config.get("exit_enabled") is not gate
            or any(k not in config or type(config[k]) is not type(v) or config[k] != v
                   for k, v in design["fixed_settings"].items())
            or type(actual) is not list or any(type(v) is not int for v in actual)
            or actual != list(vector)):
        raise ValueError("opening config or ordered destination vector disagrees with the arm")
    if (type(sites) is not list or len(sites) != 3
            or any(type(s) is not dict or s.get("regime") != r or s.get("initial_regime") != r
                   for s, r in zip(sites, placement, strict=True))):
        raise ValueError("opening regime placement disagrees with the arm")
    comparable = {k: v for k, v in opening.items() if k != VECTOR_FIELD}
    comparable["config"] = {k: v for k, v in config.items() if k != "exit_enabled"}
    comparable["sites"] = [{k: v for k, v in s.items() if k not in ("regime", "initial_regime")}
                           for s in sites]
    return sha256(json.dumps(comparable, sort_keys=True, allow_nan=False).encode("utf-8")).hexdigest()


def rotation_moderation(vector_contrasts):
    """Mean concentrated minus uniform, from four exact ordered contrasts."""
    if len(vector_contrasts) != 4 or any(type(x) not in (int, Fraction) for x in vector_contrasts):
        raise ValueError("four ordered exact vector contrasts required")
    uniform, *rotations = vector_contrasts
    return Fraction(sum(rotations), 3) - uniform


def preflight():
    design = load_design()
    keys = world_keys(design)
    return {
        "schema": "institutional-lab/ordered-receiving-site-exit-preflight/v1",
        "status": "protocol_frozen_no_worlds_run",
        "design_sha256": DESIGN_SHA256,
        "parent": PARENT,
        "key_fields": list(KEY_FIELDS),
        "ordered_key_sha256": sha256(base._pretty(keys)).hexdigest(),
        "planned_worlds": len(keys),
        "planned_blocks": len(design["environments"]) * len(design["seeds"]),
        "worlds_per_block": 48,
        "planned_uniform_to_rotation_exit_off_pairs": 144,
        "physical_group_capacity": design["physical_group_capacity"],
        "site_admission_ceilings": design["site_admission_ceilings"],
        "sum_of_policy_limits_each_vector": 96,
        "founders_per_opening_origin": design["founders_per_opening_origin"],
        "ticks": design["ticks"],
        "seeds": design["seeds"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="also verify the retained preflight bytes")
    data = base._pretty(preflight())
    if parser.parse_args().check and data != PREFLIGHT.read_bytes():
        raise ValueError("retained preflight differs")
    print(data.decode("utf-8"), end="")


if __name__ == "__main__":
    main()
