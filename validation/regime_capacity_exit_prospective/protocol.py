"""Freeze and score, but never execute, the integrated capacity-by-exit panel."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
DESIGN = Path(__file__).with_name("design.json")
PREFLIGHT = Path(__file__).with_name("preflight.json")
DESIGN_SHA256 = "03c11b568f947df5763c2819a8d2f97f4e3b75455fb1348c79f6fa35b52febcf"
PLACEMENT_DESIGN = "validation/regime_placement_exit/design.json"
RESULT = "institutional-lab/shared-capacity-exit-cells/v1"
METRICS = ("founder_meal_units", "founder_survivors", "distinct_founder_movers")
MOVEMENT = ("household_commits", "person_crossings", "transport_food_units", "capacity_rejected_requests")
CELL_FIELDS = (
    "environment", "seed", "placement", "group_capacity", "exit_enabled", "opening_sha256",
    "opening_founders", "native_trace_sha256", "closing_rng_sha256", "origins", "world_movement",
)
OPENING_FIELDS = (
    "claims", "config", "groups", "office", "people", "politics", "resources", "rng", "sites", "trait_hashes",
)
HEX = re.compile(r"[0-9a-f]{64}")


def _unique_fields(items):
    out = {}
    for label, value in items:
        if label in out:
            raise ValueError(f"duplicate JSON field: {label}")
        out[label] = value
    return out


def _no_nonfinite(text):
    raise ValueError(f"nonfinite JSON: {text}")


def parse(raw):
    return json.loads(raw, object_pairs_hook=_unique_fields, parse_constant=_no_nonfinite)


def _pretty(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def _pin(path, receipt):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != receipt["sha256"] or len(raw) != receipt.get("bytes", len(raw)):
        raise ValueError(f"pinned source differs: {path.name}")
    return raw


def _load():
    design = parse(_pin(DESIGN, {"sha256": DESIGN_SHA256}))
    reported = {}
    for name, receipt in design["overlap_reference_files"].items():
        reported[name] = parse(_pin(ROOT / name, receipt))
    for name, receipt in design["runtime_reference_files"].items():
        _pin(ROOT / name, receipt)
    old = reported[PLACEMENT_DESIGN]
    settings = dict(old["settings"])
    prior_capacity = settings.pop("group_capacity")
    settings["conflict_enabled"] = False
    derived = [int.from_bytes(sha256((design["seed_prefix_utf8"] + str(i)).encode("utf-8")).digest()[:4], "big")
               for i in design["seed_indices"]]
    old_seeds = {name: item["seeds"] for name, item in reported.items()}
    prior = {seed for seeds in old_seeds.values() for seed in seeds}
    if (design["schema"] != "institutional-lab/shared-capacity-exit-design/v1"
            or settings != design["fixed_settings"] or settings["conflict_enabled"] is not False
            or old["ticks"] != design["ticks"] or old["environments"] != design["environments"]
            or old_seeds != design["checked_reference_seeds"] or set(derived) & prior
            or derived != design["seeds"] or len(set(derived)) != 4
            or design["group_capacities"] != [prior_capacity, 36] or prior_capacity != 32
            or design["exit_enabled"] != [False, True]
            or design["placements"] != list(map(list, permutations(design["roles"])))
            or design["founders_per_opening_origin"] != settings["founders_per_group"]):
        raise ValueError("predeclared design, settings, placement, or seed overlap mismatch")
    return design


def _fields(record, keys, label):
    if type(record) is not dict or record.keys() != set(keys):
        raise ValueError(f"invalid {label} fields")


def opening_digest(opening):
    """Hash the supplied complete opening projection, omitting only four assigned fields."""
    _fields(opening, OPENING_FIELDS, "opening projection")
    if type(opening["config"]) is not dict or type(opening["sites"]) is not list or len(opening["sites"]) != 3:
        raise ValueError("opening projection requires a config and three sites")

    def omit(record, names):
        if type(record) is not dict or not set(names) <= record.keys():
            raise ValueError("assigned opening fields are missing")
        return {key: value for key, value in record.items() if key not in names}

    reduced = {
        **opening,
        "config": omit(opening["config"], ("group_capacity", "exit_enabled")),
        "sites": [omit(site, ("regime", "initial_regime")) for site in opening["sites"]],
    }
    return sha256(json.dumps(reduced, sort_keys=True, allow_nan=False).encode("utf-8")).hexdigest()


def _keys(design):
    return tuple(product(design["environments"], design["seeds"], map(tuple, design["placements"]),
                         design["group_capacities"], design["exit_enabled"]))


def _preflight(design):
    keys = _keys(design)
    keys_as_arrays = [[env, seed, list(place), capacity, exit_gate] for env, seed, place, capacity, exit_gate in keys]
    block_cells = len(design["placements"]) * len(design["group_capacities"]) * len(design["exit_enabled"])
    return {
        "schema": "institutional-lab/shared-capacity-exit-preflight/v1",
        "design_sha256": DESIGN_SHA256,
        "parent": design["parent"],
        "status": "protocol_frozen_no_worlds_run",
        "planned_worlds": len(keys),
        "planned_blocks": len(keys) // block_cells,
        "worlds_per_ecology_seed_block": block_cells,
        "founders_per_opening_origin_per_world": design["founders_per_opening_origin"],
        "exact_key_plan_sha256": sha256(_pretty(keys_as_arrays)).hexdigest(),
        "world_key_order": ["environment", "seed", "placement", "group_capacity", "exit_enabled"],
        "seeds": design["seeds"],
        "checked_reference_seeds": design["checked_reference_seeds"],
        "runtime_reference_file_count": len(design["runtime_reference_files"]),
        "environments": design["environments"], "placements": design["placements"],
        "ticks": design["ticks"], "group_capacities": design["group_capacities"],
        "exit_enabled": design["exit_enabled"], "fixed_settings": design["fixed_settings"],
        "primary": design["primary"],
        "future_result_contract": {
            "schema": RESULT,
            "envelope_fields": ["schema", "design_sha256", "cells"],
            "cell_fields": list(CELL_FIELDS),
            "opening_founders": "30 ordered [native_pid, opening_site] rows; ten per site",
            "origins_fields_by_site": ["site", "founders", *METRICS],
            "world_movement_fields": list(MOVEMENT),
            "cell_digest_fields": ["opening_sha256", "native_trace_sha256", "closing_rng_sha256"],
        },
        "scope": [
            "Persistent capacity 32 versus 36 changes all uses of group_capacity, including admissions, "
            "births and recruitment; cannot isolate admission alone.",
            "No overlap with the three pinned prior seed lists or within the design, not a broader "
            "claim about all past simulations.",
            "Do not drop cells, runs, or founders by outcome; no seed, measurement or weight tuning.",
            "Identical openings within a block do not synchronize within-run realized shocks after "
            "policies diverge. Result receipts do not themselves authenticate engine execution.",
        ],
    }


def preflight():
    return _preflight(_load())


def _nonnegative(value, max_value=None):
    if type(value) is not int or value < 0 or (max_value is not None and value > max_value):
        raise ValueError("receipt count outside exact nonnegative integer bounds")
    return value


def _validate(receipt, design):
    _fields(receipt, ("schema", "design_sha256", "cells"), "result envelope")
    expected = set(_keys(design))
    if (receipt["schema"] != RESULT or receipt["design_sha256"] != DESIGN_SHA256
            or type(receipt["cells"]) is not list or len(receipt["cells"]) != len(expected)):
        raise ValueError("wrong receipt evidence schema, design or number of cells")
    rows = {}
    openings = {}
    n = design["founders_per_opening_origin"]
    for cell in receipt["cells"]:
        _fields(cell, CELL_FIELDS, "cell")
        env, seed, place, cap, gate = (cell[k] for k in (
            "environment", "seed", "placement", "group_capacity", "exit_enabled",
        ))
        if (type(env) is not str or type(seed) is not int or type(cap) is not int or type(gate) is not bool
                or type(place) is not list or any(type(x) is not str for x in place)):
            raise ValueError("wrong types in cell key")
        key = (env, seed, tuple(place), cap, gate)
        if key not in expected or key in rows:
            raise ValueError("unexpected or repeated cell key")
        if any(type(cell[k]) is not str or not HEX.fullmatch(cell[k])
               for k in ("opening_sha256", "native_trace_sha256", "closing_rng_sha256")):
            raise ValueError("invalid cell digest")
        roster = cell["opening_founders"]
        if (type(roster) is not list or len(roster) != 3 * n
                or any(type(row) is not list or len(row) != 2 or type(row[0]) is not int
                       or row[0] < 0 or type(row[1]) is not int or not 0 <= row[1] < 3 for row in roster)
                or [p for p, _ in roster] != sorted({p for p, _ in roster})
                or Counter(s for _, s in roster) != {s: n for s in range(3)}):
            raise ValueError("invalid common opening founder roster")
        opening = (cell["opening_sha256"], tuple(map(tuple, roster)))
        if openings.setdefault((env, seed), opening) != opening:
            raise ValueError("opening digest or roster changes within ecology/seed block")

        origins = cell["origins"]
        if type(origins) is not list or len(origins) != 3:
            raise ValueError("expected exactly three origin records")
        for site, origin in enumerate(origins):
            _fields(origin, ("site", "founders", *METRICS), "origin")
            if type(origin["site"]) is not int or origin["site"] != site or _nonnegative(origin["founders"]) != n:
                raise ValueError("invalid origin order or fixed denominator")
            _nonnegative(origin["founder_survivors"], n)
            _nonnegative(origin["distinct_founder_movers"], n)
            _nonnegative(origin["founder_meal_units"], 2 * n * design["ticks"])

        moves = cell["world_movement"]
        _fields(moves, MOVEMENT, "world movement")
        households, persons, food, rejected = [_nonnegative(moves[k]) for k in MOVEMENT]
        movers = sum(o["distinct_founder_movers"] for o in origins)
        if (households > persons or movers > persons or (households == 0 and (persons or food))
                or (not gate and (households or persons or food or movers or rejected))):
            raise ValueError("invalid native movement accounting or exit-off move")
        rows[key] = cell
    if rows.keys() != expected:
        raise ValueError("incomplete exact-cell receipt")
    return rows, openings


def _signed(value):
    return {"exact": str(value), "sign": "positive" if value > 0 else "negative" if value < 0 else "tie"}


def _scores(items, design):
    n = design["founders_per_opening_origin"]
    origins = defaultdict(Counter)
    worlds = defaultdict(Counter)
    arm_size = Counter()
    for cell in items:
        cap, gate = cell["group_capacity"], cell["exit_enabled"]
        arm_size[cap, gate] += 1
        worlds[cap, gate].update(cell["world_movement"])
        for role, origin in zip(cell["placement"], cell["origins"], strict=True):
            origins[cap, gate, role].update({m: origin[m] for m in METRICS})
    capacities = design["group_capacities"]
    neo, *comparators = design["roles"]
    if len(set(arm_size.values())) != 1:
        raise ArithmeticError("unbalanced scoring arms")
    denominator = n * next(iter(arm_size.values()))

    def relative(metric, capacity, comparator, gate):
        return Fraction(origins[capacity, gate, neo][metric] - origins[capacity, gate, comparator][metric],
                        denominator)

    def compare(metric, comparator):
        contrasts = {
            cap: relative(metric, cap, comparator, True) - relative(metric, cap, comparator, False)
            for cap in capacities
        }
        lo, hi = capacities
        return {
            "neo_minus_comparator_exit_effect_by_capacity": {str(k): _signed(v) for k, v in contrasts.items()},
            "capacity36_minus_capacity32": _signed(contrasts[hi] - contrasts[lo]),
        }

    return {
        "opening_founders_per_origin_per_capacity_exit_arm": denominator,
        "per_comparator": {
            c: {"primary_founder_meal_units": compare(METRICS[0], c), "secondary": {
                m: compare(m, c) for m in METRICS[1:]
            }}
            for c in comparators
        },
        "absolute_arms": [
            {
                "group_capacity": cap, "exit_enabled": gate, "worlds": arm_size[cap, gate],
                "founder_totals_by_opening_regime": {
                    role: {m: origins[cap, gate, role][m] for m in METRICS} for role in design["roles"]
                },
                "founder_rates_per_opening_founder_by_regime": {role: {
                    m: str(Fraction(origins[cap, gate, role][m], denominator)) for m in METRICS
                } for role in design["roles"]},
                "native_world_movement_totals": {m: worlds[cap, gate][m] for m in MOVEMENT},
            }
            for cap, gate in product(capacities, design["exit_enabled"])
        ],
    }


def score(receipt):
    design = _load()
    if _pretty(_preflight(design)) != PREFLIGHT.read_bytes():
        raise ValueError("frozen preflight snapshot does not match design")
    rows, openings = _validate(receipt, design)
    return {
        "schema": "institutional-lab/shared-capacity-exit-score/v1",
        "design_sha256": DESIGN_SHA256,
        "validated_cells": len(rows),
        "primary_direction": design["primary"]["direction"],
        "pooled": _scores(rows.values(), design),
        "by_ecology": {env: _scores([v for k, v in rows.items() if k[0] == env], design)
                       for env in design["environments"]},
        "by_ecology_seed_block": [
            {
                "environment": env, "seed": seed, "opening_sha256": openings[env, seed][0],
                **_scores([v for k, v in rows.items() if k[:2] == (env, seed)], design),
            }
            for env, seed in product(design["environments"], design["seeds"])
        ],
        "scope": [
            "Exact reduction of supplied cells, not authentication of engine runs or trace hashes. "
            "A future independent execution review must check native logs and opening projection.",
            "Capacity is persistent, not an admission-only switch. System-wide treatments and differing "
            "within-run paths are combined in these factorial contrasts.",
            "Comparison is separate for each named comparator, fixed opening founders only, "
            "equal weight across ecologies, seeds and placements. Negative and positive directions "
            "describe relative exit responses, not welfare or gains in every arm.",
            "Capacity rejections count native admission:capacity decision events, not unique applicants, "
            "latent demand, or proof a move would occur with a larger cap.",
            "No sample probabilities, confidence intervals, empirical calibration, or general regime claim.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="operation", required=True)
    for action in ("preflight", "score"):
        cmd = commands.add_parser(action)
        cmd.add_argument("--output", type=Path, help="new file, never overwritten")
        if action == "score":
            cmd.add_argument("result_json", type=Path)
    args = parser.parse_args()
    report = preflight() if args.operation == "preflight" else score(parse(args.result_json.read_bytes()))
    data = _pretty(report)
    if args.output is None:
        print(data.decode("utf-8"), end="")
    else:
        with args.output.open("xb") as file:
            file.write(data)


if __name__ == "__main__":
    main()
