"""Paired one-queue sensitivity to reversing the simulator's household order."""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from institutional_lab.integrated_society import IntegratedSocietyWorld
from institutional_lab.paired_exit_assay import _digest, _rng_states
from validation.regime_single_queue_forecast import assay as forecast

HERE = Path(__file__).resolve().parent
risk, timing = forecast.risk, forecast.timing
TICK = 3
FORECAST_SHA256 = "c269c845557f319bb96572148ce1b6103ba73fdf1ffdcb8be130e7ffc4f12721"
STATES = ("both", "baseline_only", "reverse_only", "neither")


def opening(world):
    return _digest(dict(world=risk.placement.opening_digest(world), tick=world.tick,
                        observations=world.observations, outflows=world.outflows,
                        prior_applications=[[e["tick"],e["origin"],e["destination"],e["household"]] for e in world.mechanism_events
                                            if e["event"] == "migration_committed"]))


def capture(world, event_start, before_cost):
    commits = tuple(e for e in world.mechanism_events[event_start:] if e["event"] == "migration_committed")
    movers = {}
    for e in commits:
        if e["tick"] != TICK or e["origin"] == e["destination"]:
            raise ArithmeticError("commit outside the queue")
        for p in e["household"]:
            if p in movers or world.people[p].group != e["destination"]:
                raise ArithmeticError("duplicate crossing or incorrect closing residence")
            movers[p] = (e["origin"], e["destination"])
    cost = sum(e["food_cost"] for e in commits)
    if cost != world.outflows["migration"] - before_cost:
        raise ArithmeticError("cost differs from the migration ledger")
    return dict(movers=movers, households=len(commits), cost=cost,
                rng_sha256=_digest(_rng_states(world)))


class QueueWorld(timing.TimingWorld):
    reverse_queue = False

    def _order_migration_queue(self, households):
        ordered = super()._order_migration_queue(households)
        if self.tick == TICK:
            self.receipt_order = tuple(reversed(ordered)) if self.reverse_queue else tuple(ordered)
            return self.receipt_order
        return ordered

    def _migration_phase(self):
        if self.tick != TICK:
            return super()._migration_phase()
        stamp = opening(self)
        states = _digest(_rng_states(self))
        fork = deepcopy(self, {id(self.technology): self.technology})  # immutable recipes
        if opening(fork) != stamp:
            raise ArithmeticError("counterfactual queue opening differs")
        fork.reverse_queue = True
        event_start = len(self.mechanism_events)
        before_cost = self.outflows["migration"]
        IntegratedSocietyWorld._migration_phase(fork)
        fork.check()
        alt = capture(fork, event_start, before_cost)
        result = super()._migration_phase()
        base = capture(self, event_start, before_cost)
        if self.receipt_order != tuple(reversed(fork.receipt_order)):
            raise ArithmeticError("queue ordering not precisely reversed")
        if base["rng_sha256"] != states or alt["rng_sha256"] != states:
            raise ArithmeticError("queue replay consumed random draws")
        self.snapshots[TICK] += (dict(opening_sha256=stamp,
            order_sha256=_digest(self.receipt_order), reverse_order_sha256=_digest(fork.receipt_order),
            queue_households=len(self.receipt_order), base=base, alt=alt),)
        return result


def paired_outcomes(people, base, alt):
    cells = dict.fromkeys(STATES, 0)
    switched = 0
    for pid, origin in people.items():
        a, b = base.get(pid), alt.get(pid)
        if any(x is not None and (x[0] != origin or x[1] == origin) for x in (a,b)):
            raise ArithmeticError("crossing inconsistent with opening origin")
        cells["both" if a and b else "baseline_only" if a else "reverse_only" if b else "neither"] += 1
        switched += a is not None and b is not None and a[1] != b[1]
    return dict(**cells, destination_switched=switched)


def summarize(rows):
    tally = {key: sum(r[key] for r in rows) for key in (*STATES, "destination_switched")}
    b, l, g = (tally[k] for k in ("both", "baseline_only", "reverse_only"))
    return dict(**tally, baseline=b+l, reversed=b+g, net=g-l,
                identity_changed=l+g+tally["destination_switched"])


def report():
    raw = (forecast.HERE/"report.json").read_bytes()
    if sha256(raw).hexdigest() != FORECAST_SHA256:
        raise ValueError("frozen forecast archive hash mismatch")
    archive = json.loads(raw)
    old = {(c["environment"], c["seed"], tuple(c["placement"])): c for c in archive["cells"]}
    cells = []
    for environment, seed, placement, case, snapshots in risk.observed_panel(forecast.TARGET_SEEDS, QueueWorld):
        prior = old.pop((environment, seed, placement))
        if case["trace_sha256"] != prior["trace_sha256"]:
            raise ArithmeticError("baseline differs from the frozen forecast")
        roster, picks, delta = snapshots[TICK]
        founders = dict(case["founders"])
        eligible = {p: src for p, src in roster.items() if p in founders}
        if any(founders[p] != src for p, src in eligible.items()):
            raise ArithmeticError("founder outside opening origin")
        a, b = delta.pop("base"), delta.pop("alt")
        baseline = timing.movers(case["trace"][TICK-1])
        if a["movers"] != baseline:
            raise ArithmeticError("baseline captured journal differs from full trace")
        for name in ("off","on"):
            ids = [p for p in eligible if timing.preference(picks, p) == name]
            if [len(ids), sum(p in baseline for p in ids)] != prior["counts"][str(TICK)]["current_screen"][name]:
                raise ArithmeticError("baseline at-risk cohort differs from frozen forecast")
        all_crossers = paired_outcomes(eligible, a["movers"], b["movers"])
        by_origin = {}
        for i, regime in enumerate(placement):
            group = {p: src for p, src in eligible.items() if src == i}
            by_origin[regime] = paired_outcomes(group, a["movers"], b["movers"])
        if summarize([all_crossers]) != summarize(by_origin.values()):
            raise ArithmeticError("origin regime partitions do not reconcile")
        changed = [[p, a["movers"][p][1] if p in a["movers"] else None,
                    b["movers"][p][1] if p in b["movers"] else None]
                   for p in sorted(eligible) if a["movers"].get(p) != b["movers"].get(p)]
        if len(changed) != summarize([all_crossers])["identity_changed"]:
            raise ArithmeticError("changed identities do not reconcile")
        cells.append(dict(environment=environment,seed=seed,placement=list(placement),**delta,
                          baseline_trace_sha256=case["trace_sha256"], common_queue_rng_sha256=a["rng_sha256"],
                          all_founders=all_crossers, origins=by_origin, changed=changed,
                          all_households=dict(baseline=a["households"], reverse=b["households"]),
                          all_food_cost=dict(baseline=a["cost"], reverse=b["cost"])))
    if old:
        raise ArithmeticError("incomplete fixed world panel")
    return dict(schema="institutional-lab/regime-queue-reversal/v1",
                scope="matched one-queue synthetic order sensitivity, not real migration or a regime effect",
                queue=TICK, baseline_design_sha256=archive["design_sha256"],
                baseline_forecast_sha256=FORECAST_SHA256, cells=cells,
                total=summarize([c["all_founders"] for c in cells]),
                by_environment={e: summarize([c["all_founders"] for c in cells if c["environment"]==e])
                                for e in risk.base.ENVIRONMENTS},
                by_seed={str(s): summarize([c["all_founders"] for c in cells if c["seed"]==s])
                         for s in forecast.TARGET_SEEDS},
                by_origin_regime={r: summarize([c["origins"][r] for c in cells]) for r in risk.base.PLACEMENTS[0]})


if __name__ == "__main__":
    print(risk.base.encode(report()).decode("ascii"), end="")
