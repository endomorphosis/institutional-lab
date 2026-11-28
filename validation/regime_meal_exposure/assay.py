"""Separate meal-phase reach from intake without changing simulator dynamics."""
import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

from institutional_lab.integrated_society import IntegratedConfig
from institutional_lab.meal_phase_observer import MealPhaseWorld
from validation.regime_placement_exit.assay import run_cell

SOURCE = Path(__file__).resolve().parents[1] / "regime_placement_exit" / "report.json"
ROLES = ("neo_monarchy", "resident_vote", "hereditary")
SCOPES = (*ROLES, "all_founders")
FIELDS = ("possible", "opening", "reached", "units")


class ExposureObserver:
    """Record only exact founding cohort labels and actual phase attendance."""

    def __init__(self):
        self.rows = []
        self.cursor = 0

    def capture(self, world, rows):
        phases = world.meal_phase_rows[self.cursor:]
        self.cursor += len(phases)
        phase = {r["pid"]: r for r in phases}
        obs = {r["pid"]: r for r in rows}
        if (len(phase) != len(phases) or not set(phase) <= set(obs)
                or any(r["tick"] != world.tick or
                       r["consumption"] != obs[pid]["consumption"] for pid, r in phase.items())
                or any(r["consumption"] for pid, r in obs.items() if pid not in phase)):
            raise ArithmeticError("Observer does not reconcile to finalized meal observations")
        self.rows.append((set(obs), {pid: p["consumption"] for pid, p in phase.items()}))

    def finish(self, cell):
        founders = dict(cell["founders"])
        counts = {s: Counter() for s in SCOPES}
        for opening, reached in self.rows:
            for pid, origin in founders.items():
                for scope in (cell["placement"][origin], "all_founders"):
                    count = counts[scope]
                    count["possible"] += 1
                    count["opening"] += pid in opening
                    count["reached"] += pid in reached
                    count["units"] += reached.get(pid, 0)
        out = {s: {key: v[key] for key in FIELDS} for s, v in counts.items()}
        for site in cell["sites"]:
            if out[site["initial_regime"]]["units"] != site["founder_meals"]:
                raise ArithmeticError("Founder origin units do not reproduce the native result")
        return out


def components(off, on, worlds):
    """Exact symmetric two-factor decomposition on pooled phase-attendance counts."""
    if type(worlds) is not int or worlds <= 0:
        raise ValueError("Positive world denominator required")
    for row in (off, on):
        x, o, n, m = (row[k] for k in FIELDS)
        if any(type(v) is not int for v in (x, o, n, m)) or not (
                0 <= n <= o <= x and 0 <= m <= 2*n):
            raise ValueError("Infeasible nested exposure counts")
    if off["possible"] != on["possible"]:
        raise ValueError("Fixed founder exposure denominators must match")
    change = Fraction(on["units"] - off["units"], worlds)
    n0, n1 = off["reached"], on["reached"]
    rate0 = Fraction(off["units"], n0) if n0 else None
    rate1 = Fraction(on["units"], n1) if n1 else None
    reach = intake = None
    if rate0 is not None and rate1 is not None:
        reach = Fraction(n1-n0, 2*worlds) * (rate1+rate0)
        intake = Fraction(n1+n0, 2*worlds) * (rate1-rate0)
        if reach+intake != change:
            raise ArithmeticError("Decomposition does not close")
    render = lambda x: None if x is None else str(x)
    row = {}
    for mode, data, rate in (("off", off, rate0), ("on", on, rate1)):
        row[mode] = {**data, "units_per_reached": render(rate),
                     "not_alive_at_opening": data["possible"]-data["opening"],
                     "opened_but_missed_phase": data["opening"]-data["reached"]}
    return dict(**row, change_units_per_world=str(change),
                reach_component_per_world=render(reach), intake_component_per_world=render(intake))


def report(source, *, with_trace=False):
    design = source["design"]
    cells = []
    for block in source["blocks"]:
        environment, seed = block["environment"], block["seed"]
        for frozen in block["cells"]:
            register = ExposureObserver()
            world_config = IntegratedConfig(**design["settings"], environment=environment,
                                            horizon=design["ticks"], exit_enabled=frozen["exit_enabled"])
            cell = run_cell(world_config, seed, tuple(frozen["placement"]),
                            world_type=MealPhaseWorld, on_tick=register.capture)
            if {k: v for k, v in cell.items() if k != "trace"} != frozen:
                raise ArithmeticError("Instrumented run did not reproduce the frozen native cell")
            entry = dict(environment=environment, seed=seed, placement=cell["placement"],
                         exit_enabled=cell["exit_enabled"], counts=register.finish(cell))
            if with_trace:
                initial = dict(cell["founders"])
                entry.update(founders=cell["founders"], phase=[
                    [[pid, pid in opening, reached.get(pid)] for pid in sorted(initial)]
                    for opening, reached in register.rows])
            cells.append(entry)
    summary = {}
    for env in [*design["environments"], "pooled"]:
        rows = [c for c in cells if env in (c["environment"], "pooled")]
        n = len(rows)//2
        if not n or len(rows) != 2*n or sum(c["exit_enabled"] for c in rows) != n:
            raise ArithmeticError("Incomplete treatment arms")
        summary[env] = {s: components(*[
            {k: sum(c["counts"][s][k] for c in rows if c["exit_enabled"] == gate)
             for k in FIELDS} for gate in (False, True)], n) for s in SCOPES}
    return dict(schema="institutional-lab/regime-meal-exposure/v1", synthetic=True,
                cells=cells, summary=summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-trace", action="store_true")
    args = parser.parse_args()
    print(json.dumps(report(json.loads(SOURCE.read_text()), with_trace=args.with_trace),
                     sort_keys=True, separators=(",", ":")))
