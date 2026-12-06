"""Fixed-record outcome consistency for the pinned synthetic v26 coalition traces."""

import json
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from .coalition_outcome_support import SOURCE, SOURCE_SHA256, observe


OUTCOMES = ("lawful", "capture", "incumbent")
_PREFERENCE_FIELDS = (
    "lawful_value_after_comply", "lawful_value_after_harm",
    "capture_value_after_comply", "capture_value_after_harm",
)


def _decision_key(round_record, decision, scenario):
    # Archive-scoped equality, not a claim that these fields suffice in real decisions.
    audit = round_record["opening_due_audit"]
    actor_inputs = tuple(
        (
            row["actor_id"], row["available"], row["budget"], row["force"], row["operation_cost"],
            *(config[field] for field in _PREFERENCE_FIELDS),
        )
        for row, config in zip(decision["actors"], scenario["actors"])
    )
    return (
        audit["target"], audit["effective_tick"], round_record["tick"],
        decision["ruler_force"], scenario["successor"], scenario["capture_candidate"], actor_inputs,
    )


def _minimum_edits_by_total(groups):
    """For each attainable aggregate, minimize changed selected outcomes."""
    states = {(0, 0, 0): 0}
    for menu, selected in groups:
        next_states = {}
        for totals, cost in states.items():
            for chosen in menu:
                result = tuple(n + len(selected) * (k == chosen) for n, k in zip(totals, OUTCOMES))
                edits = cost + sum(k != chosen for k in selected)
                next_states[result] = min(next_states.get(result, edits), edits)
        states = next_states
    return states


def _rows(data):
    checked = observe(data)
    groups = defaultdict(list)
    for raw_case, case in zip(data["cases"], checked["cases"]):
        for raw, row in zip(raw_case["rows"], case["rounds"]):
            if row["opening_due_audit"] is None or row["recorded_pure_equilibria"] == 0:
                continue
            decision, = (e for e in raw["events"]
                         if e["group"] == 0 and e["event"] == "executive_enforcement")
            key = _decision_key(row, decision, raw_case["initial_scenario"])
            menu = tuple(k for k in OUTCOMES if row["classified_profile_counts"][k])
            profiles = frozenset(tuple(p) for p in decision["all_history_equilibria"]["harm"])
            groups[key].append((case["case"], row["tick"], menu, profiles,
                                row["selected_administrative_outcome"]))
    return checked, tuple(groups.values())


def replay(path=SOURCE):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("frozen v26 trace SHA256 mismatch")
    checked, groups = _rows(json.loads(raw))
    common, independent, repeated, actual = [], [], [], []
    for group in groups:
        menu, profiles = group[0][2:4]
        if any(row[2:4] != (menu, profiles) for row in group):
            raise ValueError("matched decision keys have different archived menus")
        selected = tuple(row[-1] for row in group)
        actual.extend(selected)
        common.append((menu, selected))
        independent.extend((menu, (k,)) for k in selected)
        if len(group) > 1:
            repeated.append({
                "rows": [{"case": row[0], "tick": row[1], "selected": row[-1]} for row in group],
                "common_supported_outcomes": menu,
                "selected_outcomes_agree": len(set(selected)) == 1,
            })
    fixed = _minimum_edits_by_total(common)
    local = _minimum_edits_by_total(independent)
    actual_vector = tuple(actual.count(k) for k in OUTCOMES)
    return {
        "schema": "v26-coalition-common-selector/v1",
        "source": {"path": SOURCE.as_posix(), "sha256": SOURCE_SHA256, "bytes": len(raw)},
        "scope": "Archived nonempty due-audit rounds only, fixed decision records; no world replay.",
        "outcome_order": OUTCOMES,
        "selected_round_counts": actual_vector,
        "all_due_rounds": checked["due_rounds"]["rounds"],
        "excluded_due_rounds_without_pure_support": checked["fixed_record_nonempty_due_selection_envelope"][
            "excluded_empty_due_rounds"
        ],
        "included_rounds": len(actual),
        "decision_key_groups": len(common),
        "repeated_key_groups": repeated,
        "rowwise_attainable_count_vectors": sorted(local),
        "common_selector_attainable_count_vectors_and_edits": [
            {"counts": counts, "minimum_changed_outcomes": fixed[counts]} for counts in sorted(fixed)
        ],
        "minimum_changed_outcomes": min(fixed.values()),
        "minimum_changed_outcomes_preserving_selected_counts": fixed.get(actual_vector),
    }


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2, sort_keys=True))
