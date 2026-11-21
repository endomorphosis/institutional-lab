"""Synthetic mortality sensitivity local to the original terminal age."""

import json

from validation.succession_age_match.assay import ARMS
from validation.succession_synthetic_hazard.assay import (
    Child, CUTOFFS, SEEDS, STEPS, _outcome, draw, run,
)
from validation.v17_mechanisms.common_fixture import make_world

# Chosen from proximity to original cap 24, before evaluating results.
BANDS = ((23, 0), (24, 16), (25, 32), (26, 48), (None, 64))
# Refuse to describe this scenario as demographically viable if any seed ends
# extinct, or pooled final headcount or summed living snapshots falls below 80%.
SCREEN_FRACTION = (4, 5)
NAMES = ("rotation", "child_priority")


def hazard(age):
    return next(r for upper, r in BANDS if upper is None or age < upper)


class Snapshots:
    def step(self):
        result = super().step()
        if not hasattr(self, "snapshots"):
            self.snapshots = []
        self.snapshots.append((
            len(self.living()),
            sum(pid is not None and self.people[pid].alive for pid in self.executives),
        ))
        return result

    def exposure(self):
        people, occupied = map(sum, zip(*self.snapshots, strict=True))
        return dict(living_person_snapshots=people, living_office_snapshots=occupied,
                    final_living=self.snapshots[-1][0])


class NearChild(Snapshots, Child):
    def _age_mortality(self, person):
        threshold = hazard(person.age)
        event = draw(self.mortality_seed, self.tick, person.pid) < threshold
        if event:
            self.synthetic_deaths[self.tick, person.pid] = (person.age, threshold)
        return event


class NearRotation(NearChild):
    def _child_priority_enabled(self):
        return False


def near_outcome(w):
    return {**_outcome(w), **w.exposure()}


def baseline(seed, cls):
    class Baseline(Snapshots, cls):
        pass

    w, _ = make_world(seed=seed, probability=.5, horizon=STEPS, world_class=Baseline)
    for _ in range(STEPS):
        w.step()
    return dict(**w.exposure(), cumulative={str(t): sum(h.opening <= t for h in w.handovers())
                                            for t in CUTOFFS})


def evaluate():
    rows = []
    world_types = tuple(zip(NAMES, (NearRotation, NearChild), strict=True))
    for seed in SEEDS:
        near = run(seed, world_types, near_outcome)
        rows.append(dict(seed=seed, first_selector_divergence=near["first_selector_divergence"],
                         near_cap=near["arms"], fixed_cap={name: baseline(seed, cls)
                                                           for name, cls in ARMS if name in NAMES}))
    pooled = {}
    for regime in ("fixed_cap", "near_cap"):
        pooled[regime] = {}
        for arm in NAMES:
            values = [row[regime][arm] for row in rows]
            pooled[regime][arm] = dict(
                cumulative={str(t): sum(v["cumulative"][str(t)] for v in values) for t in CUTOFFS},
                final_living=sum(v["final_living"] for v in values),
                extinct_seeds=[s for s, v in zip(SEEDS, values, strict=True) if not v["final_living"]],
                living_person_snapshots=sum(v["living_person_snapshots"] for v in values),
                living_office_snapshots=sum(v["living_office_snapshots"] for v in values))
    screen = {}
    floor, denominator = SCREEN_FRACTION
    for arm in NAMES:
        n, f = (pooled[regime][arm] for regime in ("near_cap", "fixed_cap"))
        screen[arm] = dict(
            no_extinction=not n["extinct_seeds"],
            final_headcount=denominator*n["final_living"] >= floor*f["final_living"],
            living_exposure=denominator*n["living_person_snapshots"] >= floor*f["living_person_snapshots"],
        )
    return dict(scope="synthetic sensitivity only; no calendar mapping", step_horizon=STEPS,
                age_after_tick_bands=BANDS, threshold_denominator=64, fertility_setting="1/2",
                exit_enabled=False, screen_floor=SCREEN_FRACTION, screen=screen,
                pooled=pooled, results=rows)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
