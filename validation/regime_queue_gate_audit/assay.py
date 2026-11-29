"""Reconcile changed queue-3 outcomes with their ordered live gate receipts."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction as F
from hashlib import sha256
import json

from institutional_lab.integrated_society import IntegratedSocietyWorld
from institutional_lab.paired_exit_assay import _digest, _rng_states
from validation.regime_queue_request_audit.assay import EVENTS
from validation.regime_queue_reversal import assay as reversal

PARENT_SHA256 = "5f1188c4e264294453c7c512247e199fec19bc2fce54b9336626831831c85fae"
TICK = reversal.TICK


class GateWorld(reversal.QueueWorld):
    """Reuse the reversal ordering, but keep both arms' complete journals."""

    def apply_migration(self, household, destination, require_advantage=True):
        if getattr(self, "_observed_requests", None) is not None:
            key = (tuple(household), destination)
            if key in self._observed_requests:
                raise ArithmeticError("duplicate live request")
            self._observed_requests[key] = (
                len(self.living(group=destination)),
                [list(self._migration_class(p)) for p in household],
            )
        return super().apply_migration(household, destination, require_advantage)

    def _migration_phase(self):
        if self.tick != TICK:
            return super()._migration_phase()
        fork = deepcopy(self, {id(self.technology): self.technology})
        stamp = reversal.opening(self)
        before_rng = _digest(_rng_states(self))
        before_obs = _digest(self.observations)
        if (reversal.opening(fork) != stamp or
                _digest(_rng_states(fork)) != before_rng):
            raise ArithmeticError("fork does not share queue opening")
        opening = {p.pid: p.group for p in self.living()}
        start = len(self.mechanism_events)
        cost = self.outflows["migration"]
        self._observed_requests, fork._observed_requests = {}, {}
        fork.reverse_queue = True
        IntegratedSocietyWorld._migration_phase(fork)
        fork.check()
        # TimingWorld, not QueueWorld: the latter would fork a second time.
        result = reversal.timing.TimingWorld._migration_phase(self)
        arms = []
        for w in (self, fork):
            log = [e for e in w.mechanism_events[start:] if e["event"] in EVENTS]
            receipt = reversal.capture(w, start, cost)
            if receipt["rng_sha256"] != before_rng:
                raise ArithmeticError("queue changed the PRNG state")
            if (_digest(w._migration_observation_snapshot) != before_obs or
                    _digest(w.observations) != before_obs):
                raise ArithmeticError("queue changed the score observation window")
            ending = {p.pid: p.group for p in w.living()}
            paths = reconcile(opening, ending, w.receipt_order, log, w.config.group_capacity,
                              w._observed_requests)
            w._observed_requests = None
            arms.append((receipt, paths))
        if self.receipt_order != tuple(reversed(fork.receipt_order)):
            raise ArithmeticError("queue orders are not reversals")
        self.snapshots[TICK] += (dict(
            opening_sha256=stamp, order_sha256=_digest(self.receipt_order),
            reverse_order_sha256=_digest(fork.receipt_order),
            queue_households=len(self.receipt_order), common_queue_rng_sha256=before_rng,
        ), *arms)
        return result


def reconcile(opening, ending, order, events, capacity, live_requests):
    """Audit full journal in processing order, including non-founder households."""
    roster = dict(opening)
    opening_counts = Counter(roster.values())
    occupancy = opening_counts.copy()
    arrivals, departures = Counter(), Counter()
    observed = dict(live_requests)
    ix = 0
    paths = {}
    for position, h in enumerate(order, 1):
        if h in paths or len(set(h)) != len(h) or not h:
            raise ArithmeticError("invalid queue roster")
        src = roster[h[0]]
        requests = []
        no_application = None
        while ix < len(events) and tuple(events[ix]["household"]) == h:
            e = events[ix]
            ix += 1
            event, reason = e["event"], e["reason"]
            if (e["tick"] != TICK or e["origin"] != src or
                    any(roster[p] != src for p in h)):
                raise ArithmeticError("event outside the live queue roster")
            if event == "migration_no_application":
                if requests:
                    raise ArithmeticError("no-application after request")
                no_application = reason
                break
            dst, quote = e["destination"], e.get("admission")
            if dst == src or any(r["destination"] == dst for r in requests):
                raise ArithmeticError("invalid destination sequence")
            occupied = occupancy[dst]
            live = observed.pop((h, dst), None)
            if (live is None or occupied != live[0] or
                    opening_counts[dst] + arrivals[dst] != occupied + departures[dst]):
                raise ArithmeticError("live occupancy differs from prefix ledger")
            scores = e.get("scores")
            margin = None
            if scores is not None:
                if [(m["pid"], m["applicant_class"]) for m in scores["members"]] != list(
                        zip(h, live[1], strict=True)):
                    raise ArithmeticError("score classes disagree with request state")
                margin = F(scores["benefit"]) - F(scores["moving_threshold"])
                if (margin <= 0) != (reason == "no_strict_advantage"):
                    raise ArithmeticError("request margin disagrees with journal")
            admission_reason = quote["reason"] if quote is not None else None
            if admission_reason == "capacity":
                if (reason != "admission:capacity" or quote["accepted"] or
                        occupied + len(h) <= capacity):
                    raise ArithmeticError("capacity rejection differs from prefix ledger")
            elif quote is not None and occupied + len(h) > capacity:
                raise ArithmeticError("late admission gate reached above capacity")
            requests.append(dict(destination=dst, result=reason, admission=quote,
                                 opening_occupied=opening_counts[dst], occupied_before=occupied,
                                 capacity=capacity, prior_arrivals=arrivals[dst],
                                 prior_departures=departures[dst], classes=live[1],
                                 margin=str(margin) if margin is not None else None))
            if event == "migration_committed":
                if reason != "accepted" or quote is None or not quote["accepted"]:
                    raise ArithmeticError("committed without accepted quote")
                for p in h:
                    roster[p] = dst
                occupancy[src] -= len(h)
                occupancy[dst] += len(h)
                departures[src] += len(h)
                arrivals[dst] += len(h)
                break
            if event != "migration_rejected":
                raise ArithmeticError("unexpected journal event")
        if not requests and no_application is None:
            raise ArithmeticError("missing application journal")
        paths[h] = dict(position=position, no_application=no_application, requests=requests)
    if observed or ix != len(events) or roster != ending or occupancy != Counter(ending.values()):
        raise ArithmeticError("incomplete journal or closing roster mismatch")
    return paths


def compare_request(base, reverse, accepted_in, destination):
    """Compare the winning destination where logged, never impute an unasked quote."""
    winning, losing = (base, reverse) if accepted_in == "baseline" else (reverse, base)
    w = winning["requests"][-1]
    if w["result"] != "accepted" or w["destination"] != destination:
        raise ArithmeticError("winning terminal receipt differs from crossing")
    other = next((r for r in losing["requests"] if r["destination"] == destination), None)
    if other is None:
        return "not_requested"
    if other["result"] == "accepted":
        raise ArithmeticError("matched destination accepted in both arms")
    if (other["result"] == "no_strict_advantage" and w.get("classes") == other.get("classes")):
        raise ArithmeticError("fixed same-destination score flipped without a class change")
    return other["result"]


def report():
    raw = (reversal.HERE / "report.json").read_bytes()
    if sha256(raw).hexdigest() != PARENT_SHA256:
        raise ValueError("queue reversal archive hash mismatch")
    archive = json.loads(raw)
    cells = {(c["environment"], c["seed"], tuple(c["placement"])): c for c in archive["cells"]}
    changed = []
    totals = Counter()
    for env, seed, placement, case, snapshots in reversal.risk.observed_panel(
            reversal.forecast.TARGET_SEEDS, GateWorld):
        prior = cells.pop((env, seed, placement))
        roster, _, stamps, (a, a_paths), (b, b_paths) = snapshots[TICK]
        if (case["trace_sha256"] != prior["baseline_trace_sha256"] or
                a["movers"] != reversal.timing.movers(case["trace"][TICK - 1]) or
                any(prior[k] != v for k, v in stamps.items())):
            raise ArithmeticError("audit replay differs from pinned opening, order or baseline")
        if a_paths.keys() != b_paths.keys():
            raise ArithmeticError("queue arms contain different households")
        founders = dict(case["founders"])
        people = {p: src for p, src in roster.items() if p in founders}
        found = reversal.paired_outcomes(people, a["movers"], b["movers"])
        if (found != prior["all_founders"] or
                dict(baseline=a["households"], reverse=b["households"]) != prior["all_households"] or
                dict(baseline=a["cost"], reverse=b["cost"]) != prior["all_food_cost"]):
            raise ArithmeticError("audit endpoints differ from pinned reversal")
        covered = set()
        identities = []
        for h in a_paths:
            eligible = sorted(people.keys() & set(h))
            if not eligible:
                continue
            if covered.intersection(eligible):
                raise ArithmeticError("eligible founder appears in two households")
            covered.update(eligible)
            pid = eligible[0]
            endpoints = tuple(x["movers"].get(pid) for x in (a, b))
            if any(tuple(x["movers"].get(p) for x in (a, b)) != endpoints for p in eligible):
                raise ArithmeticError("household outcomes disagree")
            if endpoints[0] == endpoints[1]:
                continue
            ad, bd = (x[1] if x is not None else None for x in endpoints)
            identities.extend([p, ad, bd] for p in eligible)
            comparisons = []
            for side, d in (("baseline", ad), ("reverse", bd)):
                if d is None:
                    continue
                reason = compare_request(a_paths[h], b_paths[h], side, d)
                comparisons.append(dict(accepted_in=side, destination=d, other_result=reason))
                totals[reason] += 1
            if not comparisons:
                raise ArithmeticError("changed route without a winning receipt")
            changed.append(dict(environment=env, seed=seed, placement=list(placement),
                                origin=people[pid], origin_regime=placement[people[pid]],
                                household=list(h), eligible_founders=eligible,
                                baseline=a_paths[h], reverse=b_paths[h], comparisons=comparisons))
        if sorted(identities) != prior["changed"]:
            raise ArithmeticError("changed identities differ from pinned reversal")
    if cells:
        raise ArithmeticError("incomplete pinned panel")
    return dict(schema="institutional-lab/regime-queue-gate-audit/v1",
                scope="synthetic ordered journal reconciliation, not a live-gate intervention or regime effect",
                reversal_archive_sha256=PARENT_SHA256, worlds=len(archive["cells"]), queue=TICK,
                changed_households=len(changed),
                changed_founders=sum(len(r["eligible_founders"]) for r in changed),
                winning_destination_comparisons=dict(totals), changed=changed)


if __name__ == "__main__":
    print(reversal.risk.base.encode(report()).decode("ascii"), end="")
