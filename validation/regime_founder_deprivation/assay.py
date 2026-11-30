"""Paired death and repeated zero-intake outcomes in a frozen integrated panel."""
from collections import Counter
from hashlib import sha256
import json

from institutional_lab.integrated_society import IntegratedConfig
from institutional_lab.meal_phase_observer import MealPhaseWorld
from validation.regime_meal_exposure.assay import ExposureObserver, SCOPES, SOURCE
from validation.regime_placement_exit.assay import run_cell

STATUS = ("alive_without_streak", "alive_with_streak", "dead_without_streak", "dead_with_streak")
# Coordinates are (dead by final tick, experienced a streak before closure).
FLAGS = ((0, 0), (0, 1), (1, 0), (1, 1))


def outcome(meals, survives):
    """None means no meal-phase exposure; it never qualifies as zero intake."""
    streak = any(a == b == 0 for a, b in zip(meals, meals[1:]))
    return 2*int(not survives)+int(streak)


def classify(founders, phase_rows, alive):
    if not set(alive) <= set(founders) or not phase_rows:
        raise ValueError("expected nonempty phase history and fixed founder roster")
    return {pid: outcome([reached.get(pid) for _opening, reached in phase_rows], pid in alive)
            for pid in founders}


def matrices(founders, placement, off, on):
    if set(off) != set(founders) or set(on) != set(founders):
        raise ValueError("both arms must retain the same founding identities")
    counts = {role: [[0]*4 for _ in STATUS] for role in SCOPES}
    for pid, origin in founders.items():
        for role in (placement[origin], "all_founders"):
            counts[role][off[pid]][on[pid]] += 1
    return counts


def summarize(matrix):
    old = [sum(row) for row in matrix]
    new = [sum(col) for col in zip(*matrix, strict=True)]
    net = [b-a for a, b in zip(old, new, strict=True)]
    contrasts = Counter()
    for i, a in enumerate(FLAGS):
        for j, b in enumerate(FLAGS):
            delta = (b[0]-a[0], b[1]-a[1])
            kind = ("same" if delta == (0, 0) else "worse_on_at_least_one" if min(delta) >= 0 else
                    "better_on_at_least_one" if max(delta) <= 0 else "opposite")
            contrasts[kind] += matrix[i][j]
    death, streak, either = net[2]+net[3], net[1]+net[3], sum(net[1:])
    if either != death+streak-net[3]:
        raise ArithmeticError("death/streak overlap was counted twice")
    survivors_both = sum(matrix[i][j] for i in (0, 1) for j in (0, 1))
    return dict(n=sum(old), off_counts=old, on_counts=new, paired_matrix=matrix,
                changes=dict(death=death, streak=streak, either=either, both=net[3]),
                ordered_pair_counts=dict(contrasts),
                additive_harm_change_bounds=[min(death, streak), max(death, streak)],
                both_survive=dict(n=survivors_both, off_with_streak=sum(matrix[1][:2]),
                                  on_with_streak=matrix[0][1]+matrix[1][1]))


def replay_cell(design, environment, seed, frozen):
    observed = ExposureObserver()
    config = IntegratedConfig(**design["settings"], environment=environment,
                              horizon=design["ticks"], exit_enabled=frozen["exit_enabled"])
    cell = run_cell(config, seed, tuple(frozen["placement"]), world_type=MealPhaseWorld,
                    on_tick=observed.capture)
    if {k: v for k, v in cell.items() if k != "trace"} != frozen:
        raise ArithmeticError("native cell failed to match the pinned replay")
    exposure = observed.finish(cell)
    founders = dict(cell["founders"])
    final = set(dict(cell["trace"][-1]["living"])) & set(founders)
    labels = classify(founders, observed.rows, final)
    for site in cell["sites"]:
        origin = site["site"]
        survivors = sum(labels[pid] < 2 for pid in founders if founders[pid] == origin)
        if survivors != site["founder_survivors"]:
            raise ArithmeticError("founder endpoint survival failed to reconcile")
    return founders, labels, exposure


def build(source, exposure_reference, *, source_sha256, exposure_sha256):
    pairs = []
    design = source["design"]
    old_exposures = {(c["environment"], c["seed"], tuple(c["placement"]), c["exit_enabled"]): c["counts"]
                     for c in exposure_reference["cells"]}
    if len(old_exposures) != len(exposure_reference["cells"]):
        raise ValueError("duplicate reference exposure cell")
    seen = set()
    for block in source["blocks"]:
        environment, seed = block["environment"], block["seed"]
        by_placement = {}
        for cell in block["cells"]:
            placement, gate = tuple(cell["placement"]), cell["exit_enabled"]
            key = (environment, seed, placement, gate)
            if key in seen:
                raise ValueError("duplicate replay cell")
            seen.add(key)
            founders, labels, exposure = replay_cell(design, environment, seed, cell)
            if exposure != old_exposures[key]:
                raise ArithmeticError("phase exposure failed to match prior report")
            by_placement.setdefault(placement, {})[gate] = (founders, labels, cell["opening_sha256"])
        for placement, arms in by_placement.items():
            if set(arms) != {False, True}:
                raise ValueError("unpaired replay cell")
            (f0, off, d0), (f1, on, d1) = (arms[mode] for mode in (False, True))
            if f0 != f1 or d0 != d1:
                raise ArithmeticError("opening founder identity or state mismatch")
            pairs.append(dict(environment=environment, seed=seed, placement=placement,
                              matrix_by_origin=matrices(f0, placement, off, on)))
    if seen != old_exposures.keys():
        raise ValueError("replay does not cover the prior exposure panel")
    totals = {}
    for env in (*design["environments"], "pooled"):
        cells = [p for p in pairs if env in (p["environment"], "pooled")]
        totals[env] = {role: summarize([
            [sum(p["matrix_by_origin"][role][i][j] for p in cells) for j in range(4)]
            for i in range(4)]) for role in SCOPES}
    return dict(schema="institutional-lab/regime-founder-deprivation/v1", status_order=STATUS,
                source_sha256=source_sha256, exposure_sha256=exposure_sha256, pairs=pairs, summary=totals, empirical_evidence=False)


if __name__ == "__main__":
    parent = SOURCE.read_bytes()
    exposures = SOURCE.parent.parent/"regime_meal_exposure"/"report.json"
    phase_parent = exposures.read_bytes()
    print(json.dumps(build(json.loads(parent), json.loads(phase_parent),
                           source_sha256=sha256(parent).hexdigest(),
                           exposure_sha256=sha256(phase_parent).hexdigest()),
                     sort_keys=True, separators=(",", ":")))
