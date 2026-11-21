"""Paired engine check of opening type and realized direct-child transfer."""

from dataclasses import asdict
import json

from empirical.succession.handover import ObservedHandoverWorld
from empirical.succession.vacancy_policy import ChildPriorityWorld
from institutional_lab.paired_exit_assay import _rng_states
from validation.succession_vacancy_policy.assay import fixture


def evaluate():
    outcomes = {}
    for mode in ("eligible_children", "no_children", "funded_removal"):
        a, old, _ = fixture(ObservedHandoverWorld, mode)
        b, _, _ = fixture(ChildPriorityWorld, mode)
        parity = []
        for _ in range(2):
            for w in (a, b):
                w.step()
            parity.append(a.report() == b.report() and _rng_states(a) == _rng_states(b))
            for w in (a, b):
                w.set_actions([dict(rebate=0, divert=False, divert_actor=old) for _ in range(3)])
        selected = next(h for h in a.handovers() if h.opening == 2 and h.group == 0)
        incumbent = a.people[old]
        outcomes[mode] = dict(receipt=asdict(selected), baseline_report_and_rng_parity=parity,
                              former_threshold_state=dict(age=incumbent.age, hunger=incumbent.hunger,
                                                          maximum_age=a.config.maximum_age))
    return outcomes


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
