"""Reviewed one-shot execution of the frozen ordered receiving-site panel."""

import argparse
from dataclasses import asdict
from hashlib import sha256
import os
from pathlib import Path

from . import protocol, score
from validation.regime_admission_exit_prospective.execute import _journal
from validation.regime_capacity_exit_prospective import execute as prior_trace

HERE = Path(__file__).resolve().parent
TARGET = HERE / "execution_trace.json.gz"


def _tick_projection(world, tick, founders):
    opening = {p.pid for p in world.living()}
    obs_start, event_start = len(world.observations), len(world.mechanism_events)
    old_outflow = world.outflows.get("migration", 0)
    world.step()
    world.check()
    rows = world.observations[obs_start:]
    if (world.tick != tick or len(rows) != len(opening) or {r["pid"] for r in rows} != opening
            or any(type(r["tick"]) is not int or r["tick"] != tick
                   or r["scope"] != "final_after_migration" or type(r["consumption"]) is not int
                   or not 0 <= r["consumption"] <= 2 for r in rows)):
        raise ValueError("native final observation failed opening roster check")
    consumption = {row["pid"]: str(row["consumption"]) for row in rows}
    live = world.living()
    locations = {p.pid: p.group for p in live}
    if (len(locations) != len(live)
            or any(type(site) is not int or not 0 <= site < 3 for site in locations.values())):
        raise ValueError("invalid closing live population/site record")
    return [
        "".join(consumption.get(pid, "-") for pid, _ in founders),
        "".join("1" if pid in locations else "0" for pid, _ in founders),
        "".join(str(locations[pid]) if pid in locations else "-" for pid, _ in founders),
        _journal(world.mechanism_events[event_start:], tick),
        world.outflows.get("migration", 0) - old_outflow,
    ]


def _arm(design, key):
    # Lazy import: validation/scoring never loads the engine.
    from institutional_lab.integrated_society import IntegratedConfig
    from institutional_lab.migration_destination_admission import DestinationAdmissionWorld
    from institutional_lab.paired_exit_assay import _digest as native_digest, _rng_states

    env, seed, placement, vector, gate = key
    config = IntegratedConfig(**design["fixed_settings"], environment=env, horizon=design["ticks"],
                              group_capacity=design["physical_group_capacity"], exit_enabled=gate)
    world = DestinationAdmissionWorld(seed=seed, config=config, regimes=placement,
                                      destination_admission_ceilings=vector)
    world.check()
    opening = protocol.opening_digest(dict(
        configured_destination_admission_ceilings=list(world.destination_admission_ceilings),
        config=asdict(world.config), sites=world.societies, groups=world.groups,
        people=[asdict(p) for p in world.people.values()],
        resources=[s.report() for s in world.resource_states], claims=world.claim_report(),
        office=world.executives, politics=world.political_states, rng=_rng_states(world),
        trait_hashes=[world.initial_trait_hash, world.initial_social_trait_hash,
                      world.initial_reproductive_trait_hash],
    ), key, design)
    roster = sorted([p.pid, p.group] for p in world.living())
    prior_trace._founder_roster(roster, design["founders_per_opening_origin"])
    if world.tick != 0 or world.outflows.get("migration", 0):
        raise ValueError("world opening tick or migration outflow is not zero")
    ticks = []
    for tick in range(1, design["ticks"] + 1):
        ticks.append(_tick_projection(world, tick, roster))
        if (world.config.group_capacity != design["physical_group_capacity"]
                or world.config.exit_enabled is not gate or world.destination_admission_ceilings != vector
                or any(tuple(s[field] for s in world.societies) != placement
                       for field in ("regime", "initial_regime"))):
            raise ValueError("fixed arm setting or regime assignment changed")
    if sum(row[4] for row in ticks) != world.outflows.get("migration", 0):
        raise ValueError("final migration outflow does not reconcile")
    return opening, roster, dict(
        placement=list(placement), destination_admission_ceilings=list(vector), exit_enabled=gate,
        ticks=ticks, native_trace_sha256=prior_trace._digest(ticks),
        closing_rng_sha256=native_digest(_rng_states(world)),
    )


def _collect(design, runner_sha256, scorer_sha256, arm_runner):
    blocks = {}
    for key in protocol.world_keys(design):
        env, seed, *_ = key
        opening, roster, arm = arm_runner(design, key)
        block = blocks.setdefault((env, seed), dict(
            environment=env, seed=seed, opening_sha256=opening,
            opening_founders=roster, arms=[]))
        if (block["opening_sha256"], block["opening_founders"]) != (opening, roster):
            raise ValueError("declared block has a mismatched normalized opening or founder roster")
        block["arms"].append(arm)
    return dict(schema=score.TRACE, design_sha256=protocol.DESIGN_SHA256,
                runner_sha256=runner_sha256, scorer_sha256=scorer_sha256,
                blocks=list(blocks.values()))


def run_once(reviewed_runner_sha256, reviewed_scorer_sha256):
    actual_runner = sha256(Path(__file__).read_bytes()).hexdigest()
    actual_scorer = sha256(Path(score.__file__).read_bytes()).hexdigest()
    if (actual_runner, actual_scorer) != (reviewed_runner_sha256, reviewed_scorer_sha256):
        raise ValueError("reviewed runner or scorer SHA256 differs from exact source")
    design = score._design()
    lock = HERE / "execution.runlock"
    candidate = HERE / "execution_candidate.json.gz"
    if any(os.path.lexists(p) for p in (TARGET, candidate)):
        raise FileExistsError("existing candidate or retained archive, do not rerun")
    with lock.open("x", encoding="utf-8") as f:
        f.write(f"{protocol.DESIGN_SHA256}\n{actual_runner}\n{actual_scorer}\n")
        f.flush()
        os.fsync(f.fileno())
    # Keep the lock on failure. Preserve completed trace bytes before scoring.
    if any(os.path.lexists(p) for p in (TARGET, candidate)):
        raise FileExistsError("candidate or retained archive appeared after acquiring run lock")
    raw = prior_trace._compact(_collect(design, actual_runner, actual_scorer, _arm))
    archive = prior_trace._gzip(raw)
    prior_trace._publish(candidate, archive)
    score.score_trace(archive, expected_runner_sha256=actual_runner,
                      expected_scorer_sha256=actual_scorer)
    os.link(candidate, TARGET)
    candidate.unlink()
    # The lock is a permanent local attempt receipt, even after success.


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviewed-runner-sha256", required=True)
    parser.add_argument("--reviewed-scorer-sha256", required=True)
    args = parser.parse_args()
    run_once(args.reviewed_runner_sha256, args.reviewed_scorer_sha256)


if __name__ == "__main__":
    main()
