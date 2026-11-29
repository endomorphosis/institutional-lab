"""Four matched queue arms: order crossed with opening/live executive scoring."""
from collections import Counter
from copy import deepcopy
from hashlib import sha256
import json

from institutional_lab.integrated_society import IntegratedSocietyWorld
from institutional_lab.paired_exit_assay import _digest, _rng_states
from validation.regime_queue_reversal import assay as reversal

TICK = reversal.TICK
REVERSAL_SHA256 = "5f1188c4e264294453c7c512247e199fec19bc2fce54b9336626831831c85fae"
ARMS = ("live_baseline", "live_reverse", "opening_baseline", "opening_reverse")
CONTRASTS = {
    "order_live": ARMS[:2],
    "order_opening": ARMS[2:],
    "freeze_baseline": (ARMS[0], ARMS[2]),
    "freeze_reverse": (ARMS[1], ARMS[3]),
}


class ExecutiveWorld(reversal.QueueWorld):
    """Hold only the executive bit used in migration scoring, not office itself."""

    opening_executives = None

    def _migration_class(self, pid):
        claim, executive = super()._migration_class(pid)
        if self.opening_executives is not None:
            executive = pid in self.opening_executives
        return claim, executive

    def _migration_phase(self):
        if self.tick != TICK:
            return super()._migration_phase()
        opening = reversal.opening(self)
        initial_rng = _digest(_rng_states(self))
        observation_sha = _digest(self.observations)
        executives = frozenset(p for p in self.executives if p is not None)
        start = len(self.mechanism_events)
        cost = self.outflows["migration"]
        arms = {}
        for key in ARMS[1:]:
            fork = deepcopy(self, {id(self.technology): self.technology})
            if (reversal.opening(fork) != opening or
                    _digest(_rng_states(fork)) != initial_rng):
                raise ArithmeticError("fork did not share queue opening")
            fork.reverse_queue = key.endswith("_reverse")
            if key.startswith("opening_"):
                fork.opening_executives = executives
            IntegratedSocietyWorld._migration_phase(fork)
            fork.check()
            arms[key] = checked_capture(fork, start, cost, initial_rng, observation_sha)
        result = reversal.timing.TimingWorld._migration_phase(self)
        arms[ARMS[0]] = checked_capture(self, start, cost, initial_rng, observation_sha)
        for key, arm in arms.items():
            expected = tuple(reversed(self.receipt_order)) if key.endswith("_reverse") else self.receipt_order
            if arm["order_sha256"] != _digest(expected):
                raise ArithmeticError("order differs from assigned arm")
        self.snapshots[TICK] += (dict(opening_sha256=opening, common_rng_sha256=initial_rng,
                                      queue_households=len(self.receipt_order),
                                      executive_at_opening=sorted(executives), arms=arms),)
        return result


def checked_capture(world, start, cost, initial_rng, observation_sha):
    receipt = reversal.capture(world, start, cost)
    if (receipt.pop("rng_sha256") != initial_rng or _digest(world.observations) != observation_sha
            or _digest(world._migration_observation_snapshot) != observation_sha):
        raise ArithmeticError("queue changed scoring observations or used random draws")
    if world.opening_executives is not None:
        for row in world.mechanism_events[start:]:
            for member in (row.get("scores") or {}).get("members", []):
                if member["applicant_class"][1] != (member["pid"] in world.opening_executives):
                    raise ArithmeticError("opening executive bit not used at the scoring gate")
    return dict(**receipt, order_sha256=_digest(world.receipt_order),
                executive_at_close=sorted(p for p in world.executives if p is not None))


def contrasts(eligible, arms):
    return {k: reversal.paired_outcomes(eligible, arms[a]["movers"], arms[b]["movers"])
            for k, (a, b) in CONTRASTS.items()}


def summarize(samples):
    samples = list(samples)
    pairs = {k: reversal.summarize([s[k] for s in samples]) for k in CONTRASTS}
    order_delta = pairs["order_opening"]["net"] - pairs["order_live"]["net"]
    policy_delta = pairs["freeze_reverse"]["net"] - pairs["freeze_baseline"]["net"]
    if order_delta != policy_delta:
        raise ArithmeticError("factorial count contrasts do not reconcile")
    return dict(contrasts=pairs, crossing_count_interaction=order_delta)


def order_sensitivity(cells):
    """Classify identities, not just the magnitude of the two paired totals."""
    counts = Counter(dict(persists=0, disappears=0, emerges=0))
    for cell in cells:
        for row in cell["differing_founders"]:
            routes = row["destinations"]
            live = routes[ARMS[0]] != routes[ARMS[1]]
            frozen = routes[ARMS[2]] != routes[ARMS[3]]
            if live and frozen:
                counts["persists"] += 1
            elif live:
                counts["disappears"] += 1
            elif frozen:
                counts["emerges"] += 1
    return dict(counts)


def report():
    raw = (reversal.HERE / "report.json").read_bytes()
    if sha256(raw).hexdigest() != REVERSAL_SHA256:
        raise ValueError("reversal archive hash mismatch")
    previous = json.loads(raw)
    old = {(c["environment"], c["seed"], tuple(c["placement"])): c for c in previous["cells"]}
    cells = []
    for env, seed, placement, case, snapshots in reversal.risk.observed_panel(
            reversal.forecast.TARGET_SEEDS, ExecutiveWorld):
        prior = old.pop((env, seed, placement))
        roster, _, data = snapshots[TICK]
        arms = data.pop("arms")
        live, rev = (arms[k] for k in ARMS[:2])
        if (prior["baseline_trace_sha256"] != case["trace_sha256"] or
                prior["opening_sha256"] != data["opening_sha256"] or
                prior["queue_households"] != data["queue_households"] or
                prior["common_queue_rng_sha256"] != data["common_rng_sha256"] or
                prior["order_sha256"] != live["order_sha256"] or
                prior["reverse_order_sha256"] != rev["order_sha256"] or
                live["movers"] != reversal.timing.movers(case["trace"][TICK - 1]) or
                prior["all_households"] != dict(baseline=live["households"], reverse=rev["households"]) or
                prior["all_food_cost"] != dict(baseline=live["cost"], reverse=rev["cost"])):
            raise ArithmeticError("live arms differ from pinned reversal")
        founders = dict(case["founders"])
        eligible = {p: src for p, src in roster.items() if p in founders}
        if any(founders[p] != src for p, src in eligible.items()):
            raise ArithmeticError("founder outside opening origin")
        outcomes = contrasts(eligible, arms)
        origins = {r: contrasts({p: src for p, src in eligible.items() if src == i}, arms)
                   for i, r in enumerate(placement)}
        if summarize(origins.values()) != summarize([outcomes]):
            raise ArithmeticError("origin pool does not reconcile")
        closed = {k: {p: dst for p, (_, dst) in a["movers"].items()} for k, a in arms.items()}
        original_changes = [[p, closed[ARMS[0]].get(p), closed[ARMS[1]].get(p)]
                            for p in sorted(eligible)
                            if closed[ARMS[0]].get(p) != closed[ARMS[1]].get(p)]
        if outcomes["order_live"] != prior["all_founders"] or original_changes != prior["changed"]:
            raise ArithmeticError("live crossing outcomes differ from pinned reversal")
        differs = []
        for p in sorted(eligible):
            exits = {k: closed[k].get(p) for k in ARMS}
            if len(set(exits.values())) != 1:
                differs.append(dict(founder=p, origin=eligible[p], destinations=exits))
        cells.append(dict(environment=env, seed=seed, placement=list(placement), **data,
                          live_baseline_trace_sha256=case["trace_sha256"], outcomes=outcomes,
                          origins=origins, differing_founders=differs,
                          arms={k: {n: v for n, v in arms[k].items() if n != "movers"} for k in ARMS}))
    if old:
        raise ArithmeticError("incomplete frozen design")
    total = summarize(c["outcomes"] for c in cells)
    changes = order_sensitivity(cells)
    if (changes["persists"] + changes["disappears"] != total["contrasts"]["order_live"]["identity_changed"]
            or changes["persists"] + changes["emerges"] != total["contrasts"]["order_opening"]["identity_changed"]):
        raise ArithmeticError("identity sensitivity does not reconcile")
    return dict(schema="institutional-lab/regime-queue-executive-freeze/v1",
                scope="synthetic queue-only factorial; not a succession reform or regime estimate",
                reversal_archive_sha256=REVERSAL_SHA256, queue=TICK, worlds=len(cells),
                arms=list(ARMS), cells=cells,
                total=total, order_sensitive_identities=changes,
                all_household_commits={k: sum(c["arms"][k]["households"] for c in cells) for k in ARMS},
                by_environment={e: summarize(c["outcomes"] for c in cells if c["environment"] == e)
                                for e in reversal.risk.base.ENVIRONMENTS},
                by_origin_regime={r: summarize(c["origins"][r] for c in cells)
                                  for r in reversal.risk.base.PLACEMENTS[0]})


if __name__ == "__main__":
    print(reversal.risk.base.encode(report()).decode("ascii"), end="")
