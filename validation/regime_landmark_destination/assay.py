"""First-phase destination forecasts on untouched eight-tick simulated paths."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from validation.opening_exit_opportunity import assay as opening
from validation.regime_destination_replication import assay as pinned
from validation.regime_destination_transfer import assay as baseline
from validation.regime_placement_exit import assay as placement

HERE = Path(__file__).resolve().parent
SEEDS = (892, 893, 894, 895)
METHODS = ("score_only", "score_with_opening_admission")
OUTCOMES = ("hit", "miss", "uniform")


def preferred(rows, screened):
    """Require both margins observable; never assign hard zero probability."""
    if len(rows) != 2:
        raise ValueError("exactly two alternative sites required")
    if any(row["margin"] is None for row in rows):
        return None
    favorable = sorted((F(r["margin"]), r["destination"]) for r in rows
                       if F(r["margin"]) > 0 and (not screened or r["accepted"]))
    if not favorable or (len(favorable) == 2 and favorable[0][0] == favorable[1][0]):
        return None
    return favorable[-1][1]


class OpeningWorld(IntegratedSocietyWorld):
    """Observe before the first rotating queue request and never again."""
    landmark = None

    def _migration_phase(self):
        if self.landmark is None:
            candidates = defaultdict(list)
            for row in opening.opening_rows(self):
                h, dest = tuple(row["household"]), row["destination"]
                if (row["tick"] != 1 or row["request"] is not None
                        or row["origin"] == dest):
                    raise ArithmeticError("not a first-phase pre-request comparison")
                quote = self.admission_quote(h, dest)
                candidates[h].append(dict(origin=row["origin"], destination=dest,
                                          margin=row["margin"], accepted=quote["accepted"]))
            by_person = {}
            for h, rows in candidates.items():
                src = rows[0]["origin"]
                if ({r["origin"] for r in rows} != {src}
                        or {r["destination"] for r in rows} != set(baseline.SITES) - {src}
                        or set(h) & by_person.keys()):
                    raise ArithmeticError("not a unique two-option household")
                lean = [preferred(rows, screened) for screened in (False, True)]
                by_person.update({pid: (src, *lean) for pid in h})
            self.landmark = by_person
        return super()._migration_phase()


def count_endpoints(case, snapshot, crossed_first_tick=None):
    """Score the same eligible people for both forecasts and uniform."""
    start, finish = dict(case["founders"]), dict(case["trace"][-1]["living"])
    counts = {m: {i: Counter(dict.fromkeys(OUTCOMES, 0)) for i in baseline.SITES}
              for m in METHODS}
    first_crossers = {pid for move in case["trace"][0].get("moves", []) for pid in move["people"]}
    for pid, src in sorted(start.items()):
        if crossed_first_tick is not None and (pid in first_crossers) != crossed_first_tick:
            continue
        dest = finish.get(pid)
        if dest is None or dest == src:
            continue
        recorded_src, *preferred_sites = snapshot.get(pid, (src, None, None))
        if (recorded_src != src or any(d is not None and (d not in baseline.SITES or d == src)
                                       for d in preferred_sites)):
            raise ArithmeticError("landmark and original physical origin disagree")
        for method, pick in zip(METHODS, preferred_sites, strict=True):
            key = "uniform" if pick is None else "hit" if pick == dest else "miss"
            counts[method][src][key] += 1
    return counts


def score(counts):
    """Exact conditional Brier for a 3/4 tilt, with 1/2 when abstaining."""
    n = sum(counts.values())
    return F(counts["hit"] + 9 * counts["miss"] + 4 * counts["uniform"], 8 * n) if n else None


def summarize(cells):
    summary = {}
    for method in METHODS:
        rows = {i: {k: sum(c["counts"][method][i][k] for c in cells) for k in OUTCOMES}
                for i in baseline.SITES}
        total = {k: sum(r[k] for r in rows.values()) for k in OUTCOMES}
        each = {i: score(row) for i, row in rows.items()}
        equal = sum(each.values()) / len(each) if all(v is not None for v in each.values()) else None
        pooled = score(total)
        summary[method] = dict(outcomes=total, endpoint_movers=sum(total.values()),
                               mover_pooled=str(pooled) if pooled is not None else None,
                               equal_origin=str(equal) if equal is not None else None,
                               pooled_minus_uniform=str(pooled - F(1, 2)) if pooled is not None else None,
                               origin={str(i): {"outcomes": rows[i], "brier": str(v) if v is not None
                                                else None} for i, v in each.items()})
    return summary


def run_case(config, seed, p):
    worlds = []

    def factory(**kwargs):
        w = OpeningWorld(**kwargs)
        worlds.append(w)
        return w

    replay = placement.run_cell(config, seed, p, world_type=factory)
    control = placement.run_cell(config, seed, p)
    if replay != control or len(worlds) != 1 or worlds[0].landmark is None:
        raise ArithmeticError("observer altered path or landmark was not reached")
    counts = count_endpoints(replay, worlds[0].landmark)
    return dict(environment=config.environment, seed=seed, placement=list(p),
                opening_sha256=replay["opening_sha256"], trace_sha256=replay["trace_sha256"],
                counts=counts, by_first_tick_crossing={
                    label: count_endpoints(replay, worlds[0].landmark, crossed)
                    for label, crossed in (("crossed", True), ("did_not_cross", False))
                })


def report():
    design = pinned.get_design()
    if set(SEEDS) & (set(baseline.SEEDS) | set(pinned.FRESH_SEEDS)):
        raise ValueError("first-phase seeds overlap prior destination panels")
    cells = []
    for env, seed in product(baseline.ENVIRONMENTS, SEEDS):
        cfg = IntegratedConfig(**design["settings"], horizon=design["ticks"], environment=env,
                               exit_enabled=True)
        block = [run_case(cfg, seed, p) for p in baseline.PLACEMENTS]
        if len({c["opening_sha256"] for c in block}) != 1:
            raise ArithmeticError("declared opening changed with placement")
        cells.extend(block)
    return dict(schema="institutional-lab/regime-landmark-destination/v1",
                scope="Model-internal tick-1 pre-request landmark, surviving opening endpoint movers",
                design_sha256=pinned.DESIGN_SHA256, seeds=SEEDS, worlds=len(cells), cells=cells,
                uniform_on_same_movers="1/2", preferred_probability="3/4",
                combined=summarize(cells),
                by_first_tick_crossing={k: summarize([{"counts": c["by_first_tick_crossing"][k]}
                                                     for c in cells])
                                        for k in ("crossed", "did_not_cross")},
                by_environment={e: summarize([c for c in cells if c["environment"] == e])
                                for e in baseline.ENVIRONMENTS},
                by_seed={str(s): summarize([c for c in cells if c["seed"] == s]) for s in SEEDS})


if __name__ == "__main__":
    print(baseline.encode(report()).decode("ascii"), end="")
