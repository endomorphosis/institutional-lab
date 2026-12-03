"""Read-only administrative outcome support of six frozen group-0 coalition traces."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from .coalition_enforcement_game import CoalitionEnforcementGame, SecurityActor, terminal_outcome


SOURCE = Path("validation/v26_coalition/integrated_trajectories.json")
SOURCE_SHA256 = "f9a0ce730e4e083e5176805b8144210130413b0a573662443a8f0e8ce57f6f53"
SOURCE_SCHEMA = "coalition-enforcement-integrated-controls/v1"
CASES = ("paired_refusal", "paired_removal", "free_rider", "costly_standoff", "capture", "no_pure")
HISTORIES = ("comply", "harm")
CLASSES = ("all_lawful", "optional_lawful", "no_lawful", "empty_pure")
SELECTIONS = ("lawful", "nonlawful", "unplayed")
_OUTCOMES = ("lawful", "capture", "incumbent")
_UTILITY_NAMES = tuple(f"{kind}_value_after_{h}" for kind in ("lawful", "capture") for h in HISTORIES)


def _check(condition, error):
    if not condition:
        raise ValueError(error)


def _int(value, label):
    _check(type(value) is int and value >= 0, f"invalid integer {label}")
    return value


def _pair(value):
    if value is None:
        return None
    _check(type(value) is dict and set(value) == {"pid", "effective_tick"}, "malformed pending audit")
    tick = _int(value["effective_tick"], "effective tick")
    _check(tick > 0, "pending audit effective tick must be positive")
    return _int(value["pid"], "audit target"), tick


def _profiles(profiles, count):
    _check(type(profiles) is list, "archived profiles must be listed")
    answer = []
    for profile in profiles:
        _check(type(profile) is list and len(profile) == count and all(
            state in ("stand_down", "support_order", "support_capture") for state in profile
        ), "incompatible archived profile")
        answer.append(tuple(profile))
    _check(len(set(answer)) == len(answer), "duplicate archived equilibrium profile")
    return answer


def _archived_game(event, scenario, opening):
    configured = scenario["actors"]
    archived = event["actors"]
    _check(type(configured) is list and type(archived) is list and len(configured) == len(archived),
           "archived roster does not match scenario")
    roster = []
    for config, row in zip(configured, archived):
        inputs = {k: _int(row[k], k) for k in ("actor_id", "force", "budget", "operation_cost")}
        _check(all(inputs[k] == _int(config[k], k) for k in ("actor_id", "force", "operation_cost"))
               and type(row["available"]) is bool, "archived actor inputs disagree with the scenario")
        roster.append(SecurityActor(**inputs, available=row["available"],
                                    **{name: config[name] for name in _UTILITY_NAMES}))
    ruler = _int(event["ruler_force"], "recorded incumbent parameter")
    _check(ruler in (0, _int(scenario["ruler_force"], "scenario incumbent parameter")),
           "archived incumbent input outside scenario")
    successor = _int(scenario["successor"], "scenario successor")
    # Allowed order support is only encountered if it was archived from the
    # actual game. Nominee eligibility is not independently observable here;
    # setting true for a distinct nominee changes nothing for profiles without order support.
    return CoalitionEnforcementGame(tuple(roster), ruler, _int(scenario["capture_candidate"], "capture nominee"),
                                    lawful_available=successor != opening)


def _classify_round(r, event, scenario, opening, audit):
    tick = r["tick"]
    state = r["state"]
    _check(_int(state["last_tick"], "state last tick") == tick, "snapshot tick mismatch")
    _check(event["mode"] == "security_coalition" and _int(event["target"], "target") == opening,
           "unsupported mode or event target inconsistent with opening controller")
    due = audit is not None and audit[1] <= tick
    _check(type(event["observed_harm"]) is bool and event["observed_harm"] == due,
           "signal does not match opening audit")
    if due:
        _check(audit[0] == opening and state["legal_removal_target"] == audit[0]
               and state["legal_successor"] == scenario["successor"], "due audit target or successor mismatch")
    _check(event["legal_successor"] == state["legal_successor"], "event and snapshot legal successor differ")
    _check(event["selection_policy"] == scenario["selection"], "event and scenario selection policy differ")

    game = _archived_game(event, scenario, opening)
    archive = event["all_history_equilibria"]
    _check(type(archive) is dict and set(archive) == set(HISTORIES), "missing archived history profiles")
    parsed = {h: _profiles(archive[h], len(game.actors)) for h in HISTORIES}
    # Only classify the profiles actually recorded; no NE search or game solve.
    classified = {h: {p: terminal_outcome(game, h, p) for p in parsed[h]} for h in HISTORIES}
    observed = "harm" if due else "comply"
    options = classified[observed]
    _check(_int(event["equilibrium_count"], "equilibrium count") == len(options),
           "observed equilibrium count disagrees with archived array")
    chosen = event["selected"]
    status = event["coordination_status"]
    if not options:
        _check(chosen is None and status == "unresolved_no_pure_equilibrium",
               "unplayed round claimed selected or resolved")
        _check(event["actor_payoffs"] is None and event["lawful_force"] is None
               and event["capture_force"] is None, "unexpected outcomes for unplayed round")
        outcome = None
        selected_controller = "unplayed"
    else:
        chosen_tuple = _profiles([chosen], len(game.actors))[0]
        _check(chosen_tuple in options and status == "selected_pure_equilibrium",
               "selection is not a member of the observed archived set")
        outcome = options[chosen_tuple]
        selected_controller = outcome.controller
        _check(_int(event["lawful_force"], "archived lawful aggregate") == outcome.lawful_force
               and _int(event["capture_force"], "archived capture aggregate") == outcome.capture_force
               and tuple(map(Fraction, event["actor_payoffs"])) == outcome.actor_payoffs,
               "selected profile terminal record disagrees with existing classifier")
    selected_kind = "unplayed" if outcome is None else "lawful" if selected_controller == "lawful" else "nonlawful"
    success = outcome is not None and outcome.successful
    attempted = outcome is not None and any(a != "stand_down" for a in chosen)
    expected_controller = (scenario["successor"] if selected_controller == "lawful" else
                           scenario["capture_candidate"] if selected_controller == "capture" else opening)
    expected_cost = int(outcome.total_operation_spent) if outcome is not None else 0
    participants = [actor.actor_id for actor, action in zip(game.actors, chosen or ()) if action != "stand_down"]
    _check(event["attempted"] is attempted and event["successful"] is success
           and _int(event["operation_spent"], "selected operation spend") == expected_cost
           and event["participants"] == participants, "selected flags or participation record mismatch")
    _check(all(_int(x, "actual controller") == expected_controller for x in (
        event["actual_controller"], r["controller"], state["actual_controller"], state["treasury_custodian"],
    )), "selected outcome inconsistent with administrative closing record")
    _check(event["dispute"] == state["dispute"]
           and (not success or state["dispute"] == ("captured" if selected_controller == "capture"
                                                    else "enforced" if due else "coerced_installation")),
           "selected outcome inconsistent with administrative dispute label")

    counts = Counter(out.controller for out in options.values())
    support = ("empty_pure" if not options else "all_lawful" if counts["lawful"] == len(options)
               else "optional_lawful" if counts["lawful"] else "no_lawful")
    return {
        "tick": tick,
        "opening_due_audit": {"target": audit[0], "effective_tick": audit[1]} if due else None,
        "observed_signal": "due_audit" if due else "no_due_signal",
        "recorded_pure_equilibria": len(options),
        "classified_profile_counts": {k: counts[k] for k in _OUTCOMES},
        "lawful_support": support,
        "selected_status": selected_kind,
        "selected_administrative_outcome": selected_controller,
        "selected_involved_attempt": attempted,
    }


def _case(case):
    name = case["case"]
    rows = case["rows"]
    _check(type(rows) is list and len(rows) == 4 and not case["interventions"],
           "unexpected horizon or intervention in frozen case")
    scenario = case["initial_scenario"]
    _check(case["designated_successor"] == scenario["successor"]
           and case["security_actors"] == [a["actor_id"] for a in scenario["actors"]],
           "case and scenario identities differ")
    opening = _int(case["initial_controller"], "initial controller")
    audit = _pair(case["initial_pending_audit"])
    results = []
    decisions = []
    captures = 0
    for tick, r in enumerate(rows, 1):
        _check(_int(r["tick"], "tick") == tick and r["conservation"] is True,
               "invalid tick or source conservation flag")
        events = [e for e in r["events"] if _int(e["group"], "event group") == 0]
        _check(all(_int(e["tick"], "event tick") == tick for e in events), "group-0 event tick mismatch")
        decisions_here = [e for e in events if e["event"] == "executive_enforcement"]
        _check(len(decisions_here) == 1 and not any(e["event"] in (
            "stale_audit_ignored", "enforcement_unavailable"
        ) for e in events), "expected one supported focal administrative decision")
        e = decisions_here[0]
        result = _classify_round(r, e, scenario, opening, audit)
        captures += result["selected_administrative_outcome"] == "capture"
        _check(_int(r["state"]["capture_count"], "capture count") == captures, "capture count mismatch")
        pending = r["pending_audits"]
        _check(type(pending) is dict and all(type(k) is str and k == str(int(k)) and int(k) >= 0 for k in pending),
               "pending audit group keys must be canonical JSON strings")
        closed = _pair(pending.get("0"))
        remaining = None if result["opening_due_audit"] is not None and e["successful"] else audit
        if closed != remaining:
            _check(closed is not None and closed[1] == tick+1 and any(
                x["event"] == "executive_diversion" and x["pid"] == closed[0] for x in events
            ), "unexpected closing audit change")
        results.append(result)
        decisions.append(e)
        opening = r["controller"]
        audit = closed
    return {"case": name, "rounds": results}, decisions


def _summarize(rows):
    counts = Counter(x["lawful_support"] for x in rows)
    selected = Counter(x["selected_status"] for x in rows)
    outcomes = Counter(x["selected_administrative_outcome"] for x in rows)
    return {
        "rounds": len(rows), "lawful_support_counts": {k: counts[k] for k in CLASSES},
        "selected_status_counts": {k: selected[k] for k in SELECTIONS},
        "selected_administrative_outcome_counts": {k: outcomes[k] for k in (*_OUTCOMES, "unplayed")},
    }


def observe(data):
    """Observe source-shaped input; CLI additionally requires the exact frozen SHA256."""
    try:
        _check(type(data) is dict and data["schema"] == SOURCE_SCHEMA, "unsupported input schema")
        _check(type(data["cases"]) is list and tuple(case["case"] for case in data["cases"]) == CASES,
               "unexpected frozen case set/order")
        parsed = [_case(raw) for raw in data["cases"]]
        cases = [summary for summary, _ in parsed]
        a, b = parsed[0][1][2], parsed[1][1][2]
        scenario_pairs = [{k: v for k, v in c["initial_scenario"].items() if k != "selection"}
                          for c in data["cases"][:2]]
        _check(scenario_pairs[0] == scenario_pairs[1] and all(a[k] == b[k] for k in (
            "observed_harm", "all_history_equilibria", "actors", "ruler_force", "target", "legal_successor"
        )) and a["observed_harm"] and (
            cases[0]["rounds"][2]["opening_due_audit"] == cases[1]["rounds"][2]["opening_due_audit"]
        ), "paired tick-3 support or recorded inputs differ")
        due_rows = [r for c in cases for r in c["rounds"] if r["opening_due_audit"] is not None]
        no_signal = [r for c in cases for r in c["rounds"] if r["opening_due_audit"] is None]
    except (KeyError, TypeError) as exc:
        raise ValueError(f"invalid trace fields: {exc}") from exc
    due = _summarize(due_rows)
    low = due["lawful_support_counts"]["all_lawful"]
    high = low + due["lawful_support_counts"]["optional_lawful"]
    n = due["rounds"] - due["lawful_support_counts"]["empty_pure"]
    episodes = {
        (case["case"], r["opening_due_audit"]["target"], r["opening_due_audit"]["effective_tick"])
        for case in cases for r in case["rounds"] if r["opening_due_audit"] is not None
    }
    return {
        "cases": cases,
        "total_recorded_rounds": len(due_rows) + len(no_signal),
        "distinct_case_scoped_due_target_effective_tick_keys": len(episodes),
        "due_rounds": due,
        "no_due_signal_rounds": _summarize(no_signal),
        "fixed_record_nonempty_due_selection_envelope": {
            "eligible_nonempty_due_rounds": n, "excluded_empty_due_rounds": due["rounds"] - n,
            "lawful_round_count_lower": low, "lawful_round_count_upper": high,
            "lawful_round_share_lower": str(Fraction(low, n)) if n else None,
            "lawful_round_share_upper": str(Fraction(high, n)) if n else None,
            "lawful_round_count_selected": due["selected_status_counts"]["lawful"],
            "lawful_round_share_selected": str(Fraction(due["selected_status_counts"]["lawful"], n)) if n else None,
        },
        "paired_tick_3_archive_control": {
            "same_observed_history_inputs_and_archived_profiles": True,
            "classified_profile_counts": cases[0]["rounds"][2]["classified_profile_counts"],
            "paired_refusal_selected": cases[0]["rounds"][2]["selected_administrative_outcome"],
            "paired_removal_selected": cases[1]["rounds"][2]["selected_administrative_outcome"],
        },
    }


def replay(path=SOURCE):
    raw = Path(path).read_bytes()
    _check(sha256(raw).hexdigest() == SOURCE_SHA256, "frozen v26 trace SHA256 mismatch")
    return {
        "schema": "v26-coalition-outcome-support-observer/v1",
        "source": {"path": SOURCE.as_posix(), "sha256": SOURCE_SHA256, "bytes": len(raw)},
        "scope": [
            "Read-only replay of six synthetic group-0 four-tick traces. Classifies archived pure equilibrium "
            "profiles with the existing terminal outcome classifier, not a new solver or simulation.",
            "Outcome support is limited to the observed due-audit or no-due-signal history in each recorded "
            "round. No due signal is not verified innocence. Empty archived pure sets are unplayed, not "
            "inferred incumbent equilibria or evidence about mixed strategies.",
            "Capture is a different administrative outcome from lawful replacement. Nominee feasibility "
            "underlying archived lawful actions is inherited from the trace, not independently identified.",
            "The lower and upper counts allow independent row-wise choices, not independent data. "
            "Future histories and input sets can depend on prior selections, so the interval is not "
            "an implementable joint trajectory bound. Rounds and repeated due keys are not independent episodes.",
            "Administrative outcome labels are not empirical probabilities, legal determinations or real-world "
            "recommendations. Closing controller and custody are not independently measured here.",
        ],
        **observe(json.loads(raw)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=SOURCE)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.dumps(replay(args.input), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(data, end="")
    else:
        for source in (args.input, SOURCE):
            aliases = (args.output.resolve() == source.resolve()
                       or (args.output.exists() and source.exists() and args.output.samefile(source)))
            _check(not aliases, "output must not overwrite frozen source")
        args.output.write_text(data, encoding="utf-8")


if __name__ == "__main__":
    main()
