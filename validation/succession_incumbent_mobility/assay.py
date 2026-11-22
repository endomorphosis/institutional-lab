"""Validation-only officeholder-household movement ablation."""

from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path

from validation.succession_exit_holdout.assay import SEEDS, signs
from validation.succession_exit_mortality.assay import LAWS, ARMS, outcomes
from validation.v17_mechanisms.common_fixture import make_world

FILTER = "validation_officeholder_household"
STEPS = 48
FIELDS = ("office_ends", "death", "departure", "household_moves", "person_moves",
          "movement_food", "final_living", "living_person_snapshots", "living_office_snapshots")


class OfficeholderFilter:
    def apply_migration(self, household, destination, require_advantage=True):
        if set(household).intersection(self.executives):
            receipt = dict(accepted=False, reason=FILTER, household=list(household),
                           origin=self.people[household[0]].group, destination=destination)
            self._mevent("migration_rejected", **receipt)
            return receipt
        return super().apply_migration(household, destination, require_advantage)

    def _migration_phase(self):
        start = len(self.mechanism_events)
        result = super()._migration_phase()
        for e in self.mechanism_events[start:]:
            if e["event"] == "migration_committed":
                assert not set(e["household"]).intersection(self.executives)
        return result


def run_arm(seed, cls):
    class World(OfficeholderFilter, cls):
        pass

    w, setup = make_world(seed, .5, horizon=STEPS, exit_enabled=True, world_class=World)
    w.mortality_seed, w.synthetic_deaths = seed, {}
    for _ in range(STEPS):
        w.step()
    r = outcomes(w)
    assert r["departure"] == 0 and r["death_with_prior_phase_exit"] == 0
    filtered = [e for e in w.mechanism_events if e["event"] == "migration_rejected"
                and e["reason"] == FILTER]
    counts = {k: r[k] for k in FIELDS}
    return {**counts, "screened_route_attempts": len(filtered),
            "screened_household_phases": len({(e["tick"], tuple(e["household"])) for e in filtered})}, setup


def trial(seed):
    laws = {}
    for law, classes in LAWS.items():
        pairs = [run_arm(seed, cls) for cls in classes]
        assert pairs[0][1] == pairs[1][1]
        laws[law] = dict(zip(ARMS, (r for r, _ in pairs), strict=True))
    return dict(seed=seed, laws=laws)


def summarize(rows, baseline):
    assert tuple(r["seed"] for r in rows) == tuple(r["seed"] for r in baseline["rows"]) == SEEDS
    totals = {}
    for law in LAWS:
        choices = {a: {k: sum(r["laws"][law][a][k] for r in rows)
                       for k in rows[0]["laws"][law][a]} for a in ARMS}
        gaps = [r["laws"][law]["rotation"]["office_ends"] - r["laws"][law]["priority"]["office_ends"]
                for r in rows]
        open_gaps = [p["open"] for p in baseline["pairs"] if p["law"] == law]
        totals[law] = dict(**choices, gap=signs(gaps),
                           ordinary_open_gap=signs(open_gaps),
                           closed_gap=baseline["totals"][law]["closed"]["gap"],
                           filtered_minus_open=signs([x-y for x,y in zip(gaps,open_gaps,strict=True)]))
    return dict(rows=rows, totals=totals, steps=STEPS,
                scope="synthetic ablation, not deployment or policy recommendation")


def evaluate():
    p = Path(__file__).parent.parent / "succession_exit_holdout/report.json"
    baseline = json.loads(p.read_text())
    with ProcessPoolExecutor(max_workers=4) as pool:
        return summarize(list(pool.map(trial, SEEDS)), baseline)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
