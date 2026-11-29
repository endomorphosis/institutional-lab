"""Forecast first crossing and competing outcomes from fixed pre-queue risk sets."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
from pathlib import Path

from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from validation.opening_exit_opportunity import assay as opening
from validation.regime_destination_replication import assay as pinned
from validation.regime_destination_transfer import assay as base
from validation.regime_landmark_destination.assay import preferred, SEEDS as PRIOR_LANDMARK_SEEDS
from validation.regime_placement_exit import assay as placement

HERE = Path(__file__).resolve().parent
SEEDS = (896, 897, 898, 899)
LANDMARKS = (2, 3)
HORIZON = 2
METHODS = ("neutral", "frozen_tick1_screened", "refreshed_score", "refreshed_screened")
OUTCOMES = ("cross_first_option", "cross_second_option", "death_before_cross", "alive_without_cross")


class LandmarkWorld(IntegratedSocietyWorld):
    """Record past committed crossings and pre-queue options; never intervene."""
    snapshot_ticks = (1, *LANDMARKS)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.snapshots = {}

    def _migration_phase(self):
        if self.tick in self.snapshot_ticks:
            if self.tick in self.snapshots:
                raise ArithmeticError("duplicate forecast landmark")
            prior = set()
            for e in self.mechanism_events:
                if e["event"] == "migration_committed":
                    if e["tick"] >= self.tick:
                        raise ArithmeticError("forecast was not taken before the queue")
                    prior.update(e["household"])
            risk = {p.pid: p.group for p in self.living() if p.pid not in prior}
            groups = defaultdict(list)
            for row in opening.opening_rows(self):
                h = tuple(row["household"])
                groups[h].append({**row, "accepted": self.admission_quote(
                    h, row["destination"])["accepted"]})
            methods = {}
            for h, rows in groups.items():
                src = rows[0]["origin"]
                if (len(rows) != 2 or {r["origin"] for r in rows} != {src}
                        or {r["destination"] for r in rows} != set(base.SITES) - {src}
                        or any(r["tick"] != self.tick or r["request"] is not None for r in rows)
                        or set(h) & methods.keys()):
                    raise ArithmeticError("invalid pre-queue comparison")
                picks = tuple(preferred(rows, screened) for screened in (False, True))
                methods.update(dict.fromkeys(h, picks))
            self.snapshots[self.tick] = (risk, methods)
        return super()._migration_phase()


def follow(pid, src, window):
    """First event wins; after a crossing this is no longer a death-before-cross risk."""
    options = [i for i in base.SITES if i != src]
    for step in window:
        moves = [m for m in step["moves"] if pid in m["people"]]
        closing = dict(step["living"])
        if moves:
            [m] = moves
            dest = m["destination"]
            if m["origin"] != src or dest not in options or closing.get(pid, dest) != dest:
                raise ArithmeticError("crossing inconsistent with origin or roster")
            return OUTCOMES[options.index(dest)], dest
        if pid not in closing:
            return "death_before_cross", None
        if closing[pid] != src:
            raise ArithmeticError("unlogged change of physical site")
    return "alive_without_cross", None


def summarize(rows):
    outcomes = {k: sum(r["outcomes"].get(k, 0) for r in rows) for k in OUTCOMES}
    exposure = sum(outcomes.values())
    crossed = outcomes[OUTCOMES[0]] + outcomes[OUTCOMES[1]]
    # Probabilities in this order have scale 32; all methods share non-directional masses.
    neutral = sum(outcomes[k] * (sum(v*v for v in (4, 4, 4, 20)) + 1024 - 64*p)
                  for k, p in zip(OUTCOMES, (4, 4, 4, 20)))
    out = dict(exposures=exposure, outcomes=outcomes, methods={})
    for m in METHODS:
        hit, miss, inactive = (sum(r["tilts"][m].get(k, 0) for r in rows)
                               for k in ("hit", "miss", "noncross"))
        if hit+miss > crossed or inactive > exposure-crossed:
            raise ArithmeticError("tilt count outside observed risk sets")
        delta = -15*hit + 17*miss + inactive
        out["methods"][m] = dict(tilts=dict(hit=hit, miss=miss, noncross=inactive),
            four_class_brier=str(F(neutral + 8*delta, 1024*exposure)) if exposure else None,
            delta_from_neutral=str(F(delta, 128*exposure)) if exposure else None,
            direction_only_on_crossers=str(F(hit+9*miss+4*(crossed-hit-miss), 8*crossed))
            if crossed else None)
    return out


def score_case(case, snapshots):
    initial = dict(case["founders"])
    trace = case["trace"]
    frozen = snapshots[1][1]
    result = {}
    for t in LANDMARKS:
        risk, fresh = snapshots[t]
        past = {p for step in trace[:t-1] for m in step["moves"] for p in m["people"]}
        previous_alive = dict(trace[t-2]["living"])
        if set(risk) & past or any(pid in initial and previous_alive.get(pid) != src
                                   for pid, src in risk.items()):
            raise ArithmeticError("landmark admits a prior crosser or mismatched founder")
        window = trace[t-1:t-1+HORIZON]
        if [w["tick"] for w in window] != list(range(t, t+HORIZON)):
            raise ArithmeticError("incomplete or misaligned follow-up window")
        outcomes = Counter(dict.fromkeys(OUTCOMES, 0))
        tilts = {m: Counter(dict.fromkeys(("hit", "miss", "noncross"), 0)) for m in METHODS}
        for pid, src in risk.items():
            if pid not in initial:
                continue
            if src != initial[pid]:
                raise ArithmeticError("never-crossed founder not at the opening site")
            label, dest = follow(pid, src, window)
            outcomes[label] += 1
            score, screened = fresh.get(pid, (None, None))
            for m, pick in zip(METHODS, (None, frozen.get(pid, (None, None))[1], score, screened)):
                if pick is None:
                    continue
                if pick not in base.SITES or pick == src:
                    raise ArithmeticError("tilt outside the alternative support")
                tilts[m]["noncross" if dest is None else "hit" if dest == pick else "miss"] += 1
        result[str(t)] = dict(outcomes=outcomes, tilts=tilts)
    return result


def observed_panel(seeds, observer=LandmarkWorld):
    """Yield unchanged placement replays with the requested observer snapshots."""
    design = pinned.get_design()
    seeds = tuple(seeds)
    seen = set(base.SEEDS) | set(pinned.FRESH_SEEDS) | set(PRIOR_LANDMARK_SEEDS)
    if (not seeds or any(type(x) is not int for x in seeds)
            or len(set(seeds)) != len(seeds) or set(seeds) & seen):
        raise ValueError("invalid or overlapping pre-queue risk-set seeds")
    for env, seed in product(base.ENVIRONMENTS, seeds):
        cfg = IntegratedConfig(**design["settings"], horizon=design["ticks"], environment=env,
                               exit_enabled=True)
        openings = set()
        for p in base.PLACEMENTS:
            worlds = []

            def factory(**kwargs):
                w = observer(**kwargs)
                worlds.append(w)
                return w

            traced = placement.run_cell(cfg, seed, p, world_type=factory)
            control = placement.run_cell(cfg, seed, p)
            if traced != control or len(worlds) != 1 or set(worlds[0].snapshots) != set(observer.snapshot_ticks):
                raise ArithmeticError("observer changed replay or did not reach each landmark")
            openings.add(traced["opening_sha256"])
            yield env, seed, p, traced, worlds[0].snapshots
        if len(openings) != 1:
            raise ArithmeticError("declared opening state differs across regimes")


def simulate_panel(seeds):
    """Run the pinned default observer on the requested synthetic seeds."""
    return [dict(environment=env, seed=seed, placement=list(p),
                 trace_sha256=traced["trace_sha256"], rows=score_case(traced, snapshots))
            for env, seed, p, traced, snapshots in observed_panel(seeds)]


def report():
    cells = simulate_panel(SEEDS)

    def groups(subset):
        return {str(t): summarize([c["rows"][str(t)] for c in subset]) for t in LANDMARKS}

    return dict(schema="institutional-lab/regime-migration-risk-set/v1", worlds=len(cells),
                design_sha256=pinned.DESIGN_SHA256, seeds=SEEDS, landmarks=LANDMARKS,
                followup_inclusive_ticks=HORIZON,
                shared_mass=dict(crossing="1/4", death_before_cross="1/8", alive_without_cross="5/8"),
                status="Synthetic directional diagnostic, not calibrated crossing or death hazards",
                by_landmark=groups(cells),
                by_environment={env: groups([c for c in cells if c["environment"] == env])
                                for env in base.ENVIRONMENTS},
                by_seed={str(s): groups([c for c in cells if c["seed"] == s]) for s in SEEDS},
                cells=cells)


if __name__ == "__main__":
    print(base.encode(report()).decode("ascii"), end="")
