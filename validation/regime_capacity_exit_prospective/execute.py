"""Execute the frozen capacity-by-exit panel once, or score retained native receipts."""

import argparse
import gzip
from hashlib import sha256
from io import BytesIO
from itertools import product
import json
import os
from pathlib import Path
import tempfile

from validation.regime_capacity_exit_prospective import protocol

TRACE = "institutional-lab/shared-capacity-exit-execution-record/v1"
SCORE = "institutional-lab/shared-capacity-exit-execution-score/v1"
COMMIT, REJECT, CAPACITY = "migration_committed", "migration_rejected", "admission:capacity"
LIMIT = 16 * 1024 * 1024
ARM_FIELDS = ("placement", "group_capacity", "exit_enabled", "ticks",
              "native_trace_sha256", "closing_rng_sha256")


def _compact(payload):
    return (json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def _digest(payload):
    return sha256(_compact(payload)).hexdigest()


def _gzip(raw):
    file = BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=file, mtime=0, compresslevel=9) as handle:
        handle.write(raw)
    return file.getvalue()


def _unpack(data):
    if len(data) > LIMIT:
        raise ValueError("execution archive exceeds size bound")
    if data[:2] != b"\x1f\x8b":
        return data
    with gzip.GzipFile(fileobj=BytesIO(data)) as reader:
        raw = reader.read(LIMIT + 1)
    if len(raw) > LIMIT:
        raise ValueError("expanded execution archive exceeds size bound")
    return raw


def _design():
    design = protocol._load()
    if protocol._pretty(protocol._preflight(design)) != protocol.PREFLIGHT.read_bytes():
        raise ValueError("frozen preflight mismatch")
    return design


def _plans(design):
    return (tuple(product(design["environments"], design["seeds"])),
            tuple(product(design["placements"], design["group_capacities"], design["exit_enabled"])))


def _native_journal(events, tick):
    result = []
    for event in events:
        kind = event["event"]
        if kind == COMMIT:
            final = event["food_cost"]
        elif kind == REJECT and event.get("reason") == CAPACITY:
            final = CAPACITY
        else:
            continue
        if (type(event["tick"]) is not int or event["tick"] != tick
                or event["accepted"] is not (kind == COMMIT)):
            raise ValueError("native movement journal tick or status mismatch")
        result.append([kind, event["origin"], event["destination"], list(event["household"]), final])
    return result


def _capture_tick(world, tick, founders):
    """Read final-after-migration observations, not meal-phase exposure.

    Zero can mean the engine's default for a founder lost before consumption.
    A dash means absent from final rows, i.e. not opening-alive that tick.
    """
    opening = {p.pid for p in world.living()}
    obs_start = len(world.observations)
    events_start = len(world.mechanism_events)
    before_outflow = world.outflows.get("migration", 0)
    world.step()
    world.check()
    rows = world.observations[obs_start:]
    if (world.tick != tick or len(rows) != len(opening) or {r["pid"] for r in rows} != opening
            or any(type(r["tick"]) is not int or r["tick"] != tick or r["scope"] != "final_after_migration"
                   or type(r["consumption"]) is not int or not 0 <= r["consumption"] <= 2 for r in rows)):
        raise ValueError("native final observations do not cover the living opening roster")
    meals = {r["pid"]: str(r["consumption"]) for r in rows}
    alive = {p.pid for p in world.living()}
    return [
        "".join(meals.get(pid, "-") for pid, _ in founders),
        "".join("1" if pid in alive else "0" for pid, _ in founders),
        _native_journal(world.mechanism_events[events_start:], tick),
        world.outflows.get("migration", 0) - before_outflow,
    ]


def _engine_arm(design, environment, seed, placement, capacity, gate):
    # Deliberately lazy: the score path and mocked tests never load the engine.
    from dataclasses import asdict
    from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
    from institutional_lab.paired_exit_assay import _digest as native_digest, _rng_states

    config = IntegratedConfig(**design["fixed_settings"], environment=environment,
                              horizon=design["ticks"], group_capacity=capacity, exit_enabled=gate)
    world = IntegratedSocietyWorld(seed=seed, config=config, regimes=tuple(placement))
    world.check()
    opening = protocol.opening_digest(dict(
        config=asdict(world.config), sites=world.societies, groups=world.groups,
        people=[asdict(p) for p in world.people.values()],
        resources=[s.report() for s in world.resource_states], claims=world.claim_report(),
        office=world.executives, politics=world.political_states, rng=_rng_states(world),
        trait_hashes=[world.initial_trait_hash, world.initial_social_trait_hash,
                      world.initial_reproductive_trait_hash],
    ))
    founders = sorted([p.pid, p.group] for p in world.living())
    if world.tick != 0 or world.outflows.get("migration", 0):
        raise ValueError("world opening tick or migration outflow is not zero")
    ticks = []
    for tick in range(1, design["ticks"] + 1):
        ticks.append(_capture_tick(world, tick, founders))
        if tuple(s["regime"] for s in world.societies) != tuple(placement):
            raise ValueError("fixed regime assignment changed")
    if sum(t[3] for t in ticks) != world.outflows.get("migration", 0):
        raise ValueError("final native migration outflow does not reconcile")
    return opening, founders, {
        "placement": list(placement), "group_capacity": capacity, "exit_enabled": gate,
        "ticks": ticks, "native_trace_sha256": _digest(ticks),
        "closing_rng_sha256": native_digest(_rng_states(world)),
    }


def _founder_roster(founders, n):
    if (type(founders) is not list or len(founders) != 3 * n
            or any(type(row) is not list or len(row) != 2 or type(row[0]) is not int or row[0] < 0
                   or type(row[1]) is not int or not 0 <= row[1] < 3 for row in founders)
            or [i for i, _ in founders] != sorted({i for i, _ in founders})
            or any(sum(s == site for _, s in founders) != n for site in range(3))):
        raise ValueError("invalid opening founder roster")
    return dict(founders)


def _summarize_arm(arm, founders, design, plan):
    protocol._fields(arm, ARM_FIELDS, "trace arm")
    placement, capacity, gate = plan
    if (arm["placement"] != placement or type(arm["group_capacity"]) is not int
            or arm["group_capacity"] != capacity or arm["exit_enabled"] is not gate):
        raise ValueError("trace arm does not match planned key")
    for key in ("native_trace_sha256", "closing_rng_sha256"):
        if type(arm[key]) is not str or not protocol.HEX.fullmatch(arm[key]):
            raise ValueError("invalid arm digest")
    ticks = arm["ticks"]
    if type(ticks) is not list or len(ticks) != design["ticks"] or _digest(ticks) != arm["native_trace_sha256"]:
        raise ValueError("trace length or native trace digest mismatch")
    size = len(founders)
    closing = "1" * size
    meals = dict.fromkeys(founders, 0)
    distinct = set()
    totals = dict.fromkeys(protocol.MOVEMENT, 0)
    for row in ticks:
        if type(row) is not list or len(row) != 4:
            raise ValueError("invalid native tick shape")
        meal, alive, journal, charged = row
        protocol._nonnegative(charged)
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
            if (kind not in (COMMIT, REJECT)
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
                food += protocol._nonnegative(terminal)
                totals["household_commits"] += 1
                totals["person_crossings"] += len(ids)
                distinct.update(founders.keys() & set(ids))
            elif terminal == CAPACITY:
                totals["capacity_rejected_requests"] += 1
            else:
                raise ValueError("unexpected rejection reason in restricted journal")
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


def _matrix_receipt(trace, design):
    protocol._fields(trace, ("schema", "design_sha256", "blocks"), "execution trace envelope")
    if trace["schema"] != TRACE or trace["design_sha256"] != protocol.DESIGN_SHA256:
        raise ValueError("wrong frozen execution trace schema or design")
    blocks, arms = _plans(design)
    source = trace["blocks"]
    if type(source) is not list or len(source) != len(blocks):
        raise ValueError("missing or extra trace block")
    cells = []
    for block, (env, seed) in zip(source, blocks, strict=True):
        protocol._fields(block, ("environment", "seed", "opening_sha256", "opening_founders", "arms"), "trace block")
        if (block["environment"] != env or type(block["seed"]) is not int or block["seed"] != seed
                or type(block["arms"]) is not list or len(block["arms"]) != len(arms)
                or type(block["opening_sha256"]) is not str
                or not protocol.HEX.fullmatch(block["opening_sha256"])):
            raise ValueError("unexpected, duplicated or out-of-order trace block/arms")
        original = block["opening_founders"]
        founders = _founder_roster(original, design["founders_per_opening_origin"])
        for arm, plan in zip(block["arms"], arms, strict=True):
            origins, moves = _summarize_arm(arm, founders, design, plan)
            cells.append({
                "environment": env, "seed": seed,
                **{key: arm[key] for key in ARM_FIELDS if key != "ticks"},
                "opening_sha256": block["opening_sha256"], "opening_founders": original,
                "origins": origins, "world_movement": moves,
            })
    return {"schema": protocol.RESULT, "design_sha256": protocol.DESIGN_SHA256, "cells": cells}


def _collect(design, arm_runner):
    blocks, plan = _plans(design)
    outcomes = []
    for env, seed in blocks:
        arms = []
        opening = None
        for placement, cap, gate in plan:
            digest, roster, arm = arm_runner(design, env, seed, placement, cap, gate)
            if opening is None:
                opening = (digest, roster)
            if opening != (digest, roster):
                raise ValueError("living opening founder roster or digest differs within block")
            origins = _founder_roster(roster, design["founders_per_opening_origin"])
            _summarize_arm(arm, origins, design, (placement, cap, gate))
            arms.append(arm)
        outcomes.append({
            "environment": env, "seed": seed, "opening_sha256": opening[0],
            "opening_founders": opening[1], "arms": arms,
        })
    return {"schema": TRACE, "design_sha256": protocol.DESIGN_SHA256, "blocks": outcomes}


def score_trace(data):
    raw = _unpack(data)
    trace = protocol.parse(raw)
    if raw != _compact(trace):
        raise ValueError("trace is not its canonical logical byte representation")
    receipt = _matrix_receipt(trace, _design())
    return {
        "schema": SCORE,
        "trace": {"archive_sha256": sha256(data).hexdigest(), "archive_bytes": len(data),
                  "logical_sha256": sha256(raw).hexdigest(), "logical_bytes": len(raw)},
        "frozen_cell_receipt_sha256": _digest(receipt),
        "frozen_score": protocol.score(receipt),
        "scope": [
            "Engine-free replay rehashes retained native tick projections. Closing RNG and canonical "
            "opening digests are captured during execution, not rederived from full states here.",
            "Zero is recorded final-after-migration consumption (possibly default zero without a meal); "
            "dash means absent from those rows because not alive at tick opening. This is not a reached-meal indicator.",
        ],
    }


def _publish(target, data):
    with tempfile.NamedTemporaryFile(dir=target.parent) as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
        os.link(tmp.name, target)


def run_once(target, *, arm_runner=None):
    target = Path(target)
    if not target.name.endswith(".json.gz"):
        raise ValueError("execution output must have a .json.gz suffix")
    target = target.parent.resolve(strict=True) / target.name
    if os.path.lexists(target):
        raise FileExistsError(target)
    design = _design()
    lock = target.with_name(target.name + ".runlock")
    with lock.open("x", encoding="utf-8") as file:
        file.write(protocol.DESIGN_SHA256 + "\n")
        file.flush()
        os.fsync(file.fileno())
    # The exclusive run lock is intentionally retained on any failure or interrupt.
    if os.path.lexists(target):
        raise FileExistsError(target)
    trace = _collect(design, _engine_arm if arm_runner is None else arm_runner)
    archive = _gzip(_compact(trace))
    score_trace(archive)
    _publish(target, archive)
    lock.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="action", required=True)
    runner = cmds.add_parser("execute", help="run frozen worlds once to a new gzip path")
    runner.add_argument("--output", type=Path, required=True)
    score = cmds.add_parser("score", help="verify and score a logical JSON or gzip receipt without the engine")
    score.add_argument("trace", type=Path)
    score.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.action == "execute":
        run_once(args.output)
    else:
        data = protocol._pretty(score_trace(args.trace.read_bytes()))
        if args.output is None:
            print(data.decode("utf-8"), end="")
        else:
            _publish(args.output, data)


if __name__ == "__main__":
    main()
