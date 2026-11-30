"""Deterministic constructed examples; no election data or model fitting."""
import json

from institutional_lab.ballot_voice_discipline import evaluate


def _arm(ordinary_remove, strata):
    return dict(ordinary_remove=ordinary_remove, ordinary_retain=16-ordinary_remove,
                provisional=dict(zip(("a", "b"), strata)))


def build():
    panels = {}
    for label, certificate in (
        ("aligned_slots", (8, 2)),
        ("unaligned_slots", (2, 8)),
        ("intermediate_slots", (4, 6)),
    ):
        a, b = certificate
        diversion = _arm(8, ((10, 8, a), (10, 2, b)))
        compliance = _arm(8, ((10, 2, a), (10, 2, b)))
        panels[label] = evaluate(compliance, diversion, eligible_electorate=40,
                                 counted_quorum=25, private_diversion_gain=1,
                                 office_value_lost_on_removal=3)
    strong = _arm(8, ((10, 8, 8), (10, 2, 2)))
    panels["equally_removed_even_if_compliant"] = evaluate(
        strong, strong, eligible_electorate=40, counted_quorum=25,
        private_diversion_gain=1, office_value_lost_on_removal=3)
    panels["quorum_blocks_both"] = evaluate(
        strong, strong, eligible_electorate=40, counted_quorum=27,
        private_diversion_gain=1, office_value_lost_on_removal=3)
    return dict(schema="institutional-lab/ballot-voice-discipline-examples/v1",
                role="synthetic exact model; no empirical rates or candidate behavior estimated",
                panels=panels)


if __name__ == "__main__":
    print(json.dumps(build(), indent=2, sort_keys=True))
