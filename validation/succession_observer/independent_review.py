"""Replicate the controlled assay from raw settlement and transition receipts."""

from itertools import product
import json

from empirical.succession.observer import ObservedExecutiveWorld
from validation.v17_mechanisms.common_fixture import make_world


def evaluate():
    rows = []
    for seed, audit in product(range(4), (False, True)):
        ref, _ = make_world(seed=seed, audit_effective=audit)
        observed, _ = make_world(seed=seed, audit_effective=audit, world_class=ObservedExecutiveWorld)
        initial = ref.executives[0]
        for i in (1, 2):
            reference_incumbent = ref.executives[0]
            for world in (ref, observed):
                world.set_actions([dict(rebate=0, divert=i == 1 and j == 0)
                                  for j in range(3)])
                world.step()
            report = ref.report()
            assert observed.report() == report
            evidence = [e for e in report["mechanism_events"]
                        if e.get("group") == 0 and e["event"] == "diversion_observation"]
            diversion, = evidence
            assert (diversion["pid"], diversion["tick"], diversion["amount"],
                    diversion["observed"], diversion["removal_due_tick"]) == (
                        initial, 1, 1, audit, 2 if audit else None)
            if i == 1:
                assert reference_incumbent == initial == ref.executives[0]
                expected = [(initial, 0, 2, "RIGHT_CENSORED")]
            elif audit:
                turn, = [e for e in report["mechanism_events"]
                         if e["event"] == "executive_transition"
                         and e.get("group") == 0 and e["effective_tick"] == 2]
                successor = ref.executives[0]
                assert turn["old"] == initial and turn["new"] == successor != initial
                expected = [(initial, 0, 3, "FUNDED_REMOVAL"),
                            (successor, 3, 4, "RIGHT_CENSORED")]
            else:
                assert initial == ref.executives[0]
                expected = [(initial, 0, 4, "RIGHT_CENSORED")]
            actual = [(s.executive, s.opened, s.stopped, s.evidence.name)
                      for s in observed.executive_control_spells() if s.group == 0]
            assert expected == actual
        rows.append(dict(seed=seed, audit_effective=audit, actual=actual,
                         raw_report_parity_both_steps=True))
    return dict(scope="controlled neutral simulator; selected seeds share the same opening setup",
                clock="phase index, not elapsed calendar time", rows=rows)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
