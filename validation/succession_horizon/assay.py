"""Follow the same selector experiment through multiple observation cutoffs."""

from collections import Counter
import json
from pathlib import Path

from validation.succession_age_match.assay import ARMS, _arm
from validation.succession_seed_panel.assay import SEEDS
from validation.v17_mechanisms.common_fixture import make_world

CUTS = (20, 24, 30, 36, 42, 48)


def age_deadline(opening, age, cap):
    """First opening at which age-cap death would be recognized, if no earlier end."""
    if not 0 <= age < cap or opening < 1:
        raise ValueError("need a positive-tick appointment alive below the cap")
    return opening + cap - age


def run_arm(seed, cls):
    horizon = CUTS[-1]
    w, _ = make_world(seed=seed, probability=.5, horizon=horizon, world_class=cls)
    cut_rows = {}
    for tick in range(1, horizon + 1):
        w.step()
        if tick in CUTS:
            ends = [h for h in w.handovers() if h.opening <= tick]
            cut_rows[str(tick)] = dict(
                ends=len(ends), living=len(w.living()), child_appointments=sum(h.direct_child is True for h in ends),
                age_only=sum(h.meal_death is not None and h.meal_death.conditions == ("maximum_age",)
                             for h in ends),
                vacant_slots=sum(pid is None for pid in w.executives),
                dead_pending_slots=sum(pid is not None and not w.people[pid].alive for pid in w.executives))
        if tick == 24:
            prefix = _arm(w)
    terminal = {(h.group, h.former): h for h in w.handovers()}
    ages = {(t, g): age for t, g, age in w.ages}
    appointments = Counter()
    max_age = w.config.maximum_age
    for h in w.handovers():
        if h.successor is None:
            continue
        due = age_deadline(h.opening, ages[h.opening, h.group], max_age)
        next_end = terminal.get((h.group, h.successor))
        if next_end is not None:
            assert next_end.opening > h.opening
            if next_end.meal_death is not None and next_end.meal_death.conditions == ("maximum_age",):
                assert next_end.opening == due and next_end.meal_death.tick == due - 1
                appointments["observed_at_age_deadline"] += 1
            else:
                assert next_end.opening <= due
                appointments["competing_or_joint_end"] += 1
        else:
            assert due > horizon and w.executives[h.group] == h.successor
            appointments["not_observed_by_last_opening"] += 1
    return dict(cuts=cut_rows, successor_follow_up=dict(sorted(appointments.items())), cap=max_age), prefix


def evaluate():
    prior = json.loads((Path(__file__).parent.parent / "succession_age_match/report.json").read_text())
    runs = []
    for seed, old in zip(SEEDS, prior["trajectories"], strict=True):
        assert old["seed"] == seed
        arms = {}
        for name, cls in ARMS:
            arms[name], prefix = run_arm(seed, cls)
            assert prefix == old["arms"][name], (seed, name)
        runs.append(dict(seed=seed, arms=arms))
    return dict(
        cutoffs=list(CUTS), cap=24, fertility_setting="1/2", exit_enabled=False,
        verified_previous_prefix=True,
        results=runs,
        pooled_ends={str(t): {name: sum(r["arms"][name]["cuts"][str(t)]["ends"] for r in runs)
                              for name, _ in ARMS} for t in CUTS})


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
