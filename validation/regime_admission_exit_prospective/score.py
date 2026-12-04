"""Engine-free replay and exact scoring for the frozen admission-only panel."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path

from validation.regime_admission_exit_prospective import protocol
from validation.regime_capacity_exit_prospective import execute as prior
from validation.regime_capacity_exit_prospective import protocol as base

TRACE = "institutional-lab/admission-only-exit-trace/v1"
SCORE = "institutional-lab/admission-only-exit-score/v1"
ARM_FIELDS = ("placement", "admission_policy_ceiling", "exit_enabled", "ticks",
              "native_trace_sha256", "closing_rng_sha256")
COMMIT = "migration_committed"
PHYSICAL, POLICY = "admission:capacity", "admission:policy_capacity"
METRICS = base.METRICS
MOVEMENT = ("household_commits", "person_crossings", "transport_food_units",
            "physical_capacity_rejected_requests", "policy_capacity_rejected_requests")


def _design():
    design = protocol.load_design()
    if base._pretty(protocol.preflight()) != protocol.PREFLIGHT.read_bytes():
        raise ValueError("retained preflight differs")
    if tuple(design["measurements"]["world_movement"]) != MOVEMENT:
        raise ValueError("movement fields drifted relative to the frozen design")
    return design


def validate_arm(arm, founders, design, plan):
    base._fields(arm, ARM_FIELDS, "trace arm")
    placement, ceiling, gate = plan
    if (arm["placement"] != placement or type(arm["admission_policy_ceiling"]) is not int
            or arm["admission_policy_ceiling"] != ceiling or arm["exit_enabled"] is not gate):
        raise ValueError("trace arm does not match planned key")
    for key in ("native_trace_sha256", "closing_rng_sha256"):
        if type(arm[key]) is not str or not base.HEX.fullmatch(arm[key]):
            raise ValueError("invalid arm digest")
    ticks = arm["ticks"]
    if type(ticks) is not list or len(ticks) != design["ticks"] or prior._digest(ticks) != arm["native_trace_sha256"]:
        raise ValueError("trace length or native trace digest mismatch")
    size = len(founders)
    closing = "1" * size
    meals = dict.fromkeys(founders, 0)
    distinct = set()
    totals = dict.fromkeys(MOVEMENT, 0)
    for row in ticks:
        if type(row) is not list or len(row) != 4:
            raise ValueError("invalid native tick shape")
        meal, alive, journal, charged = row
        base._nonnegative(charged)
        if (type(meal) is not str or len(meal) != size or set(meal) - set("012-")
                or type(alive) is not str or len(alive) != size or set(alive) - set("01")
                or type(journal) is not list):
            raise ValueError("invalid founder meal or alive vectors or native journal")
        for pid, consumption, before, after in zip(founders, meal, closing, alive, strict=True):
            if (consumption != "-") != (before == "1") or (before == "0" and after == "1"):
                raise ValueError("founder meal presence or survival does not match opening-alive lineage")
            if consumption != "-":
                meals[pid] += int(consumption)
        closing = alive
        closed_founders = {pid for pid, bit in zip(founders, closing, strict=True) if bit == "1"}
        committed_this_tick = set()
        food = 0
        for event in journal:
            if type(event) is not list or len(event) != 5:
                raise ValueError("invalid movement journal row")
            kind, origin, destination, ids, terminal = event
            if (kind not in (COMMIT, *protocol.REJECTIONS)
                    or any(type(s) is not int or not 0 <= s < 3 for s in (origin, destination))
                    or origin == destination or type(ids) is not list or not ids
                    or any(type(pid) is not int or pid < 0 for pid in ids) or len(set(ids)) != len(ids)
                    or set(ids) & (founders.keys() - closed_founders)):
                raise ValueError("invalid native household journal record")
            if not gate:
                raise ValueError("exit closed but relevant native movement event retained")
            if kind == COMMIT:
                if committed_this_tick.intersection(ids):
                    raise ValueError("household member committed more than once per tick")
                committed_this_tick.update(ids)
                food += base._nonnegative(terminal)
                totals["household_commits"] += 1
                totals["person_crossings"] += len(ids)
                distinct.update(founders.keys() & set(ids))
            elif kind == PHYSICAL:
                if terminal is not None:
                    raise ValueError("physical capacity rejection must have a null payload")
                totals[protocol.REJECTIONS[kind]] += 1
            else:
                if (ceiling == design["physical_group_capacity"] or type(terminal) is not list
                        or len(terminal) != 4 or any(type(x) is not int for x in terminal)):
                    raise ValueError("invalid policy capacity rejection payload or wide-arm denial")
                occupied, incoming, physical, applied_ceiling = terminal
                if (not 0 <= occupied <= physical or physical != design["physical_group_capacity"]
                        or incoming != len(ids) or applied_ceiling != ceiling
                        or not ceiling < occupied + incoming <= physical):
                    raise ValueError("policy capacity rejection occupancy or assigned ceiling mismatch")
                totals[protocol.REJECTIONS[kind]] += 1
        if food != charged:
            raise ValueError("committed move costs do not match native migration outflow delta")
        totals["transport_food_units"] += food
    return [{
        "site": site,
        "founders": sum(s == site for s in founders.values()),
        "founder_meal_units": sum(meals[i] for i, s in founders.items() if s == site),
        "founder_survivors": sum(bit == "1" and s == site
                                 for s, bit in zip(founders.values(), closing, strict=True)),
        "distinct_founder_movers": sum(founders[i] == site for i in distinct),
    } for site in range(3)], totals


def _collect(trace, design, expected_runner_sha256):
    base._fields(trace, ("schema", "design_sha256", "runner_sha256", "blocks"), "trace envelope")
    runner = trace["runner_sha256"]
    if (trace["schema"] != TRACE or trace["design_sha256"] != protocol.DESIGN_SHA256
            or type(runner) is not str or not base.HEX.fullmatch(runner)
            or (expected_runner_sha256 is not None and runner != expected_runner_sha256)):
        raise ValueError("wrong trace schema, frozen design, or runner digest")
    blocks = tuple(product(design["environments"], design["seeds"]))
    arms = tuple(product(design["placements"], design["admission_policy_ceilings"], design["exit_enabled"]))
    source = trace["blocks"]
    if type(source) is not list or len(source) != len(blocks):
        raise ValueError("missing or extra trace block")
    cells, openings = [], {}
    exit_off_pairs = 0
    for block, (env, seed) in zip(source, blocks, strict=True):
        base._fields(block, ("environment", "seed", "opening_sha256", "opening_founders", "arms"),
                     "trace block")
        if (block["environment"] != env or type(block["seed"]) is not int or block["seed"] != seed
                or type(block["arms"]) is not list or len(block["arms"]) != len(arms)
                or type(block["opening_sha256"]) is not str or not base.HEX.fullmatch(block["opening_sha256"])):
            raise ValueError("unexpected, duplicated or out-of-order trace block/arms")
        founders = prior._founder_roster(block["opening_founders"], design["founders_per_opening_origin"])
        openings[env, seed] = block["opening_sha256"]
        closed_gate = {}
        for arm, plan in zip(block["arms"], arms, strict=True):
            origins, moves = validate_arm(arm, founders, design, plan)
            placement, ceiling, gate = plan
            if not gate:
                projection = (arm["ticks"], arm["closing_rng_sha256"])
                key = tuple(placement)
                if key not in closed_gate:
                    closed_gate[key] = projection
                elif closed_gate[key] != projection:
                    raise ValueError("matched exit-off arms differ in ticks or closing RNG")
                else:
                    exit_off_pairs += 1
            cells.append({
                "environment": env, "seed": seed, "placement": placement,
                "admission_policy_ceiling": ceiling, "exit_enabled": gate,
                "origins": origins, "world_movement": moves,
            })
    if (len(cells) != len(protocol.world_keys(design))
            or exit_off_pairs != len(blocks) * len(design["placements"])):
        raise ArithmeticError("planned arm or negative-control coverage does not reconcile")
    return cells, openings, exit_off_pairs


def _scores(items, design):
    n = design["founders_per_opening_origin"]
    origins = defaultdict(Counter)
    worlds = defaultdict(Counter)
    arm_size = Counter()
    for cell in items:
        cap, gate = cell["admission_policy_ceiling"], cell["exit_enabled"]
        arm_size[cap, gate] += 1
        worlds[cap, gate].update(cell["world_movement"])
        for role, origin in zip(cell["placement"], cell["origins"], strict=True):
            origins[cap, gate, role].update({m: origin[m] for m in METRICS})
    capacities = design["admission_policy_ceilings"]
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
            "neo_minus_comparator_exit_effect_by_ceiling": {str(k): base._signed(v) for k, v in contrasts.items()},
            "ceiling36_minus_ceiling32": base._signed(contrasts[hi] - contrasts[lo]),
        }

    return {
        "opening_founders_per_origin_per_ceiling_exit_arm": denominator,
        "per_comparator": {
            c: {"primary_founder_meal_units": compare(METRICS[0], c), "secondary": {
                m: compare(m, c) for m in METRICS[1:]
            }}
            for c in comparators
        },
        "absolute_arms": [
            {
                "admission_policy_ceiling": cap, "exit_enabled": gate, "worlds": arm_size[cap, gate],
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



def score_trace(data, expected_runner_sha256=None):
    """Validate an archive and optionally check its declared runner hash; no provenance authentication."""
    raw = prior._unpack(data)
    trace = base.parse(raw)
    if raw != prior._compact(trace):
        raise ValueError("trace is not its canonical logical byte representation")
    design = _design()
    cells, openings, matching = _collect(trace, design, expected_runner_sha256)
    return {
        "schema": SCORE,
        "design_sha256": protocol.DESIGN_SHA256,
        "runner_sha256": trace["runner_sha256"],
        "trace": {"archive_sha256": sha256(data).hexdigest(), "archive_bytes": len(data),
                  "logical_sha256": sha256(raw).hexdigest(), "logical_bytes": len(raw)},
        "validated_cells": len(cells),
        "physical_group_capacity": design["physical_group_capacity"],
        "admission_policy_ceilings": design["admission_policy_ceilings"],
        "negative_control": {"exit_off_matched_ceiling_pairs": matching,
                             "identical_ticks_and_closing_rng": True},
        "primary_direction": design["primary"]["direction"],
        "pooled": _scores(cells, design),
        "by_ecology": {env: _scores([row for row in cells if row["environment"] == env], design)
                       for env in design["environments"]},
        "by_ecology_seed_block": [
            {"environment": env, "seed": seed, "opening_sha256": openings[env, seed],
             **_scores([row for row in cells if (row["environment"], row["seed"]) == (env, seed)], design)}
            for env, seed in product(design["environments"], design["seeds"])
        ],
        "scope": [
            "Engine-free reduction of retained synthetic traces. Opening and closing RNG digests are "
            "runner records, not raw states replayed here. Hash equality does not authenticate a simulator.",
            "Physical group capacity is fixed at 36. Policy ceilings 32/36 alter the receiving admission "
            "veto only; the scored trajectories may differ after that veto changes a path.",
            "Zero is a recorded final-after-migration consumption and may be a default before meals; "
            "dash indicates absent at opening. The denominator includes all opening founders.",
            "Policy and physical rejects count separate native event reasons, not latent demand or "
            "proof a rejected household would move under another arm. World crossings include nonfounders "
            "and repeat moves; origin-specific movers count distinct opening founders once.",
            "No empirical calibration, confidence intervals, causal mediation or institutional ranking.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--expected-runner-sha256")
    parser.add_argument("--output", type=Path, help="new path, never overwritten")
    args = parser.parse_args()
    data = base._pretty(score_trace(args.trace.read_bytes(), args.expected_runner_sha256))
    if args.output is None:
        print(data.decode("utf-8"), end="")
    else:
        prior._publish(args.output, data)


if __name__ == "__main__":
    main()
