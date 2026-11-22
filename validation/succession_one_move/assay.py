"""Hold one observed incumbent household at origin for one migration phase."""

from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict
import json
from pathlib import Path

from institutional_lab.paired_exit_assay import _digest, _rng_states
from validation.succession_near_cap.assay import NearChild, NearRotation
from validation.v17_mechanisms.common_fixture import make_world

FOLLOW_UP = 8
CLASSES = {"rotation": NearRotation, "priority": NearChild}


def make(seed, arm, target, veto):
    opening, site, incumbent, dest = (target[k] for k in ("opening", "origin", "incumbent", "destination"))

    class Trial(CLASSES[arm]):
        def apply_migration(self, household, destination, require_advantage=True):
            selected = self.tick == opening-1 and incumbent in household
            if selected:
                assert self.executives[site] == incumbent
                if self.probe is None:
                    self.probe = _digest(dict(people=[asdict(p) for p in self.people.values()],
                                              executives=self.executives, inventory=self.inventory(),
                                              flow_events=self.mechanism_events, rng=_rng_states(self),
                                              household=list(household), destination=destination))
                if veto:
                    self.veto_count += 1
                    return {"accepted": False}
            result = super().apply_migration(household, destination, require_advantage)
            if selected and result["accepted"]:
                assert destination == dest
                self.target_move = list(household)
            return result

    w, fixture = make_world(seed, .5, exit_enabled=True, horizon=48, world_class=Trial)
    w.mortality_seed, w.synthetic_deaths = seed, {}
    w.probe, w.veto_count, w.target_move = None, 0, None
    return w, fixture


def endpoint(w, opening, site):
    rows = [r for r in w.executive_openings() if opening <= r.effective_tick <= opening+FOLLOW_UP]
    focal = next(r for r in rows if r.effective_tick == opening and r.group == site)
    counts = Counter(r.exit_evidence().name for r in rows if r.exit_evidence() is not None)
    site_counts = Counter(r.exit_evidence().name for r in rows if r.exit_evidence() is not None and r.group == site)
    return dict(next_incumbent=focal.current, next_end=focal.exit_evidence().name if focal.exit_evidence() else None,
                all_ends=dict(counts), focal_ends=dict(site_counts))


def case(seed, arm, target):
    ordinary, a = make(seed, arm, target, False)
    changed, b = make(seed, arm, target, True)
    assert a == b
    opening, site, incumbent = (target[k] for k in ("opening", "origin", "incumbent"))
    for _ in range(opening-2):
        ordinary.step()
        changed.step()
    assert ordinary.report() == changed.report() and _rng_states(ordinary) == _rng_states(changed)
    ordinary.step()
    changed.step()
    assert ordinary.probe == changed.probe and ordinary.probe
    assert ordinary.target_move is not None and changed.target_move is None and changed.veto_count > 0
    assert changed.people[incumbent].group == site
    for _ in range(FOLLOW_UP+1):
        ordinary.step()
        changed.step()
    before, after = (endpoint(w, opening, site) for w in (ordinary, changed))
    assert before["next_end"] == "DEPARTURE" and after["next_end"] is None
    assert after["next_incumbent"] == incumbent
    return dict(seed=seed, arm=arm, target=target, matched_request_sha256=ordinary.probe,
                household=ordinary.target_move, vetoed_routes=changed.veto_count,
                ordinary=before, veto=after)


def trial(row):
    return [case(row["seed"], a, row["matrix"]["near_open"][a]["prior_phase_departures"][0]) for a in CLASSES]


def summarize(rows):
    assert [(r["seed"],r["arm"]) for r in rows] == [(s,a) for s in range(8) for a in CLASSES]
    totals = {}
    for arm in CLASSES:
        rr = [r for r in rows if r["arm"] == arm]
        totals[arm] = {p: {k: sum(r[p]["all_ends"].get(k,0) for r in rr) for k in ("DEATH","DEPARTURE")}
                       for p in ("ordinary","veto")}
    return dict(rows=rows, totals=totals, follow_up_openings=FOLLOW_UP,
                scope="near-cap discovery seeds; one preidentified household-phase veto")


def evaluate():
    prior = Path(__file__).parent.parent / "succession_exit_mortality/report.json"
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows = [r for group in pool.map(trial, json.loads(prior.read_text())["rows"]) for r in group]
    return summarize(rows)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
