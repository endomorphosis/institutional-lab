"""Execute the frozen founder panel, or score retained observations without engine imports."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import re
import tempfile

from validation.regime_deprivation_prospective import assay

TRACE_SCHEMA = "institutional-lab/founder-deprivation-prospective-observations/v1"
SCORE_SCHEMA = "institutional-lab/founder-deprivation-prospective-execution/v1"
PREFLIGHT = assay.DESIGN.with_name("preflight.json")
TRACE_DEFAULT = assay.DESIGN.with_name("execution_trace.json")
HEX = re.compile("[0-9a-f]{64}")


def _plan(design):
    return tuple(product(design["environments"], design["seeds"])), tuple(
        product(design["placements"], design["exit_enabled"])
    )


def _founders(raw, n):
    if (type(raw) is not list or len(raw) != 3 * n
            or any(type(row) is not list or len(row) != 2 or type(row[0]) is not int or row[0] < 0
                   or type(row[1]) is not int or not 0 <= row[1] < 3 for row in raw)
            or [r[0] for r in raw] != sorted({r[0] for r in raw})
            or any(sum(site == i for _, site in raw) != n for i in range(3))):
        raise ValueError("invalid opening founder roster")
    return dict(raw)


def _status(meals, alive):
    return 2 * (alive == "0") + ("00" in meals)


def _arm_labels(arm, founders, ticks):
    assay._fields(arm, ("placement", "exit_enabled", "opening_sha256", "trace_sha256",
                        "closing_rng_sha256", "meals", "alive", "site_totals"), "arm")
    if any(type(arm[key]) is not str or not HEX.fullmatch(arm[key])
           for key in ("opening_sha256", "trace_sha256", "closing_rng_sha256")):
        raise ValueError("invalid arm digest")
    meals, alive = arm["meals"], arm["alive"]
    if (type(meals) is not list or len(meals) != len(founders) or
            any(type(bits) is not str or len(bits) != ticks or set(bits) - set("012-") for bits in meals)
            or type(alive) is not str or len(alive) != len(founders) or set(alive) - set("01")):
        raise ValueError("invalid compact meal or survivor observation")
    native = arm["site_totals"]
    if (type(native) is not list or len(native) != 3 or any(
            type(row) is not list or len(row) != 3 or any(type(x) is not int or x < 0 for x in row)
            for row in native)):
        raise ValueError("invalid native founder site totals")
    actual = [[0, 0, 0] for _ in range(3)]
    labels = {}
    for (pid, site), intake, survivor in zip(founders.items(), meals, alive, strict=True):
        actual[site][0] += 1
        actual[site][1] += sum(int(x) for x in intake if x != "-")
        actual[site][2] += int(survivor)
        labels[pid] = _status(intake, survivor)
    if native != actual:
        raise ValueError("compact observations disagree with native site founder/meal/survivor totals")
    return labels


def _matrices(founders, placement, off, on):
    counts = {role: [[0]*4 for _ in range(4)] for role in (*placement, "all_founders")}
    for pid, site in founders.items():
        for role in (placement[site], "all_founders"):
            counts[role][off[pid]][on[pid]] += 1
    return counts


def _matrix_receipt(trace, design):
    assay._fields(trace, ("schema", "design_sha256", "blocks"), "trace")
    if trace["schema"] != TRACE_SCHEMA or trace["design_sha256"] != assay.DESIGN_SHA256:
        raise ValueError("incorrect trace schema or design SHA256")
    blocks, arms = _plan(design)
    if type(trace["blocks"]) is not list or len(trace["blocks"]) != len(blocks):
        raise ValueError("wrong trace block count")
    pairs = []
    for block, (env, seed) in zip(trace["blocks"], blocks, strict=True):
        assay._fields(block, ("environment", "seed", "founders", "arms"), "block")
        if block["environment"] != env or type(block["seed"]) is not int or block["seed"] != seed:
            raise ValueError("unexpected or out-of-order frozen block")
        founders = _founders(block["founders"], design["founder_count_per_origin_per_pair"])
        if type(block["arms"]) is not list or len(block["arms"]) != len(arms):
            raise ValueError("wrong arm count")
        labels, digests = {}, set()
        for arm, (placement, gate) in zip(block["arms"], arms, strict=True):
            outcome = _arm_labels(arm, founders, design["ticks"])
            if arm["placement"] != placement or arm["exit_enabled"] is not gate:
                raise ValueError("unexpected or out-of-order frozen arm")
            labels[tuple(placement), gate] = outcome, arm["opening_sha256"]
            digests.add(arm["opening_sha256"])
        if len(digests) != 1:
            raise ValueError("opening digest differs within frozen block")
        for placement in design["placements"]:
            off, d0 = labels[tuple(placement), False]
            on, d1 = labels[tuple(placement), True]
            pairs.append(dict(environment=env, seed=seed, placement=placement,
                              opening_sha256={"off": d0, "on": d1},
                              matrix_by_origin=_matrices(founders, placement, off, on)))
    return dict(schema=assay.RESULT, design_sha256=assay.DESIGN_SHA256, pairs=pairs)


def _native_arm(cell, rows):
    """Construct a small arm from an already observed native cell."""
    founders = dict(cell["founders"])
    if [r["tick"] for r in cell["trace"]] != list(range(1, len(rows)+1)):
        raise ValueError("native trace and exposure tick counts differ")
    for (opening, reached), tick in zip(rows, cell["trace"], strict=True):
        native = dict(tick["meals"])
        if (len(native) != len(tick["meals"]) or set(native) != opening & founders.keys()
                or not reached.keys() <= opening or any(
                    native[pid] != reached.get(pid, 0) for pid in native)):
            raise ValueError("native founder opening or nutrition observation mismatch")
    closing = dict(cell["trace"][-1]["living"]).keys() & founders.keys()
    if [site["site"] for site in cell["sites"]] != [0, 1, 2]:
        raise ValueError("native sites out of order")
    return dict(
        placement=cell["placement"], exit_enabled=cell["exit_enabled"],
        opening_sha256=cell["opening_sha256"], trace_sha256=cell["trace_sha256"],
        closing_rng_sha256=cell["closing_rng_sha256"],
        meals=["".join(str(reached[pid]) if pid in reached else "-" for _, reached in rows)
               for pid in founders],
        alive="".join("1" if pid in closing else "0" for pid in founders),
        site_totals=[[s["founders"], s["founder_meals"], s["founder_survivors"]] for s in cell["sites"]],
    )


def _build_block(design, env, seed, get_cell, classify, native_matrices):
    _, arms = _plan(design)
    block = dict(environment=env, seed=seed, founders=None, arms=[])
    opening = None
    native_labels = {}
    compact_labels = {}
    for placement, gate in arms:
        cell, rows = get_cell(env, seed, placement, gate)
        founders = _founders(cell["founders"], design["founder_count_per_origin_per_pair"])
        if block["founders"] is None:
            block["founders"], opening = cell["founders"], cell["opening_sha256"]
        if block["founders"] != cell["founders"] or opening != cell["opening_sha256"]:
            raise ValueError("native opening roster/site or digest differs across placements and exit arms")
        if (cell["placement"] != placement or cell["exit_enabled"] is not gate
                or len(rows) != design["ticks"]):
            raise ValueError("native arm key or horizon does not match frozen plan")
        arm = _native_arm(cell, rows)
        closed = dict(cell["trace"][-1]["living"]).keys() & founders.keys()
        native = classify(founders, rows, closed)
        compact = _arm_labels(arm, founders, design["ticks"])
        if native != compact:
            raise ValueError("native classification disagrees with compact receipt")
        native_labels[tuple(placement), gate] = native
        compact_labels[tuple(placement), gate] = compact
        block["arms"].append(arm)
    for placement in design["placements"]:
        p = tuple(placement)
        if native_matrices(founders, placement, native_labels[p, False], native_labels[p, True]) != _matrices(
                founders, placement, compact_labels[p, False], compact_labels[p, True]):
            raise ValueError("native matrices disagree with compact receipt")
    return block


def _engine_block(task):
    # Lazy imports keep the preflight/replay side free of simulator loading.
    from institutional_lab.integrated_society import IntegratedConfig
    from institutional_lab.meal_phase_observer import MealPhaseWorld
    from validation.regime_founder_deprivation.assay import classify, matrices
    from validation.regime_meal_exposure.assay import ExposureObserver
    from validation.regime_placement_exit.assay import run_cell

    design, env, seed = task

    def cell(environment, seed, placement, gate):
        observer = ExposureObserver()
        config = IntegratedConfig(**design["settings"], environment=environment,
                                  horizon=design["ticks"], exit_enabled=gate)
        native = run_cell(config, seed, tuple(placement), world_type=MealPhaseWorld,
                          on_tick=observer.capture)
        observer.finish(native)
        return native, observer.rows

    return _build_block(design, env, seed, cell, classify, matrices)


def _frozen_preflight():
    report = assay.preflight()
    raw = _pretty(report)
    if PREFLIGHT.read_bytes() != raw:
        raise ValueError("frozen preflight bytes disagree with current pinned inputs")
    return raw


def _pretty(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode("utf-8")


def _compact(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")


def execute(workers=1):
    _frozen_preflight()
    design, _ = assay._load()
    blocks, _ = _plan(design)
    tasks = [(design, env, seed) for env, seed in blocks]
    if workers == 1:
        observed = list(map(_engine_block, tasks))
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            observed = list(pool.map(_engine_block, tasks))
    out = dict(schema=TRACE_SCHEMA, design_sha256=assay.DESIGN_SHA256, blocks=observed)
    assay.score(_matrix_receipt(out, design))
    return _compact(out)


def score_trace(raw):
    preflight = _frozen_preflight()
    design, _ = assay._load()
    trace = assay._parse(raw)
    matrices = _matrix_receipt(trace, design)
    return dict(
        schema=SCORE_SCHEMA, design_sha256=assay.DESIGN_SHA256,
        source_parent=design["parent"], development_reports=design["development_reports"],
        preflight_sha256=sha256(preflight).hexdigest(),
        trace={"sha256": sha256(raw).hexdigest(), "bytes": len(raw),
               "blocks": len(trace["blocks"]), "arms": sum(len(b["arms"]) for b in trace["blocks"])},
        reconstructed_matrix_sha256=sha256(_compact(matrices)).hexdigest(),
        score=assay.score(matrices),
        scope=("Synthetic outcomes under the frozen design. Native trace and closing RNG hashes are "
               "recorded receipts, not recomputed by engine-free score. No provenance authentication."),
    )


def _write_new(path, data):
    """Publish a complete file exclusively, with no partial final pathname."""
    with tempfile.NamedTemporaryFile(dir=path.parent) as tmp:
        tmp.write(data)
        tmp.flush()
        os.fsync(tmp.fileno())
        os.link(tmp.name, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="action", required=True)
    runner = cmds.add_parser("execute")
    runner.add_argument("--output", type=Path, required=True)
    runner.add_argument("--workers", type=int, choices=range(1, 5), default=1)
    reducer = cmds.add_parser("score")
    reducer.add_argument("trace", type=Path, nargs="?", default=TRACE_DEFAULT)
    reducer.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output is not None and os.path.lexists(args.output):
        parser.error("refusing to overwrite an existing file")
    data = execute(args.workers) if args.action == "execute" else _pretty(score_trace(args.trace.read_bytes()))
    if args.output is None:
        print(data.decode("utf-8"), end="")
    else:
        _write_new(args.output, data)


if __name__ == "__main__":
    main()
