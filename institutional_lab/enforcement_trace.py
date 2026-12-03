"""Read-only observer for the frozen single-executor integrated enforcement controls."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re


SOURCE = Path("validation/v25_enforcement/integrated_trajectories.json")
SOURCE_SHA256 = "1ae6177ef57703521190e7fe72f96b16c4d6e19f86cd3b4709a71dff42443909"
SOURCE_SCHEMA = "executive-enforcement-integrated-controls/v1"
GROUP = 0
BANK = "bank:0"
SINK = "sink:executive_enforcement"
DECISION_EVENTS = {"executive_enforcement", "enforcement_unavailable"}


def _require(condition, problem):
    if not condition:
        raise ValueError(problem)


def _object(value, label):
    _require(type(value) is dict, f"invalid {label} object")
    return value


def _array(value, label):
    _require(type(value) is list, f"invalid {label} list")
    return value


def _integer(value, label, *, minimum=0):
    _require(type(value) is int and value >= minimum, f"invalid {label} integer")
    return value


def _pid(value, label):
    return None if value is None else _integer(value, label)


def _audit(value):
    if value is None:
        return None
    audit = _object(value, "pending audit")
    _require(set(audit) == {"pid", "effective_tick"}, "invalid pending audit fields")
    return _integer(audit["pid"], "audit pid"), _integer(audit["effective_tick"], "audit tick", minimum=1)


def _pending(row):
    entries = _object(row["pending_audits"], "closing pending audits")
    _require(all(re.fullmatch(r"0|[1-9][0-9]*", key) for key in entries),
             "pending audit keys must be canonical JSON group ids")
    for value in entries.values():
        _require(value is not None, "null closing pending audit")
        _audit(value)
    return _audit(entries.get(str(GROUP)))


def _scenarios(case):
    changes = {}
    initial = case["initial_scenario"]
    if initial is not None:
        initial = _config(initial)
    for entry in _array(case["interventions"], "interventions"):
        tick = _integer(entry["tick"], "intervention tick", minimum=1)
        _require(tick not in changes, "multiple interventions on one tick")
        changes[tick] = _config(entry["scenario"])
    return initial, changes


def _config(config):
    _object(config, "single-executor configuration")
    return {
        "cost": _integer(config["operation_cost"], "known operation cost"),
        "executor": _integer(config["executor"], "configured executor"),
        "successor": _pid(config["successor"], "configured successor"),
    }


def _tick_stream(row, label, tick):
    for value in _array(row[label], label):
        _object(value, label)
        _require(type(value["tick"]) is int and value["tick"] == tick, f"{label} tick mismatch")
        yield value


def _money_transfers(events, journal, executor):
    """One exact source/destination/amount journal entry per focal event amount."""
    event_amounts = Counter(
        (f"person:{_integer(e['pid'], 'diversion recipient')}",
         _integer(e["amount"], "diversion amount", minimum=1))
        for e in events if e["event"] == "executive_diversion"
    )
    journal_amounts = Counter()
    operation_amounts = []
    account = f"person:{executor}"
    for entry in journal:
        source, dest, cause = entry["source"], entry["destination"], entry["cause"]
        _require(all(type(v) is str for v in (source, dest, cause)), "invalid journal account or cause")
        amount = _integer(entry["amount"], "journal amount", minimum=1)
        if cause == "executive_diversion" and (source == BANK or dest == BANK):
            _require(source == BANK and re.fullmatch(r"person:(0|[1-9][0-9]*)", dest),
                     "invalid focal diversion accounts")
            journal_amounts[dest, amount] += 1
        if cause == "enforcement_operation" and source == account:
            _require(dest == SINK, "wrong enforcement sink for focal executor")
            operation_amounts.append(amount)
        if cause in ("enforcement_seizure", "enforcement_prepaid_offer") and account in (source, dest):
            raise ValueError("focal sanction or prepaid wage journal outside frozen controls")
    _require(event_amounts == journal_amounts, "focal diversion event/journal mismatch")
    return event_amounts, operation_amounts


def _decision(event, scenario, snapshot, due, opening_controller, executor, operation_amounts):
    observed = event["observed_harm"]
    _require(type(observed) is bool and observed == (due is not None),
             "decision due flag does not match opening pending audit")
    _require(_pid(event["target"], "decision target") == opening_controller, "decision target mismatch")
    if due:
        _require(due[0] == opening_controller, "due audit does not name the opening controller")
        _require(_pid(snapshot["legal_removal_target"], "legal target") == due[0],
                 "closing legal target does not match the due audit")
    controller = _pid(snapshot["actual_controller"], "closing controller")
    custodian = _pid(snapshot["treasury_custodian"], "closing custodian")
    successor = _pid(snapshot["legal_successor"], "closing legal successor")

    if event["event"] == "enforcement_unavailable":
        _require(not operation_amounts, "operation journal without a focal operation event")
        _require(controller == opening_controller and custodian == opening_controller,
                 "control changed despite unavailable executor")
        reasons = {"no_available_independent_executor": "no_executor",
                   "vacancy_requires_separate_succession_game": "vacancy"}
        _require(event["reason"] in reasons, "unknown unavailability reason")
        return {"outcome": reasons[event["reason"]], "operation_spent": 0}

    _require(scenario is not None and scenario["executor"] == executor
             and _integer(event["executor"], "event executor") == executor
             and event["custody_account"] == f"person:{executor}", "focal executor/custody mismatch")
    _require(_pid(event["actual_controller"], "event controller") == controller
             and _pid(event["legal_successor"], "event legal successor") == successor
             and event["dispute"] == snapshot["dispute"], "decision/closing state mismatch")
    selected = event["selected"]
    _require(selected in ("stand_down", "execute_order", "capture_office"), "invalid selected action")
    budget = _integer(event["available_budget"], "accessible budget")
    spent = _integer(event["operation_spent"], "event operation spending")
    _require(_integer(event["collected"], "collected sanction") == 0
             and _integer(event["prepaid_wage"], "prepaid wage") == 0,
             "nonzero focal sanction or prepaid wage outside frozen controls")
    attempted, successful = event["attempted"], event["successful"]
    _require(type(attempted) is bool and attempted == (selected != "stand_down")
             and type(successful) is bool and (not successful or attempted), "invalid decision flags")
    cost = scenario["cost"]
    _require(spent == (cost if attempted else 0) and spent <= budget, "operation cost/budget mismatch")
    _require(operation_amounts == ([spent] if spent else []), "focal operation event/journal mismatch")
    outcome = {
        "selected": selected, "attempted": attempted, "successful": successful,
        "accessible_budget": budget, "known_operation_cost": cost,
        "operation_spent": spent,
    }
    if not successful:
        _require(controller == opening_controller and custodian == opening_controller,
                 "control changed without a successful challenge")
        outcome["outcome"] = ("failed_challenge" if attempted else
                              "no_due_signal" if due is None else
                              "budget_blocked_stand_down" if budget < cost else "funded_stand_down")
    elif selected == "capture_office":
        _require(controller == custodian == executor and controller != opening_controller
                 and snapshot["dispute"] == "captured", "capture control/custody mismatch")
        outcome["outcome"] = "capture"
    elif due is None:
        _require(controller is not None and controller == custodian == scenario["successor"]
                 and controller != opening_controller and snapshot["dispute"] == "coerced_installation",
                 "non-audit installation control/custody mismatch")
        outcome["outcome"] = "installation_without_due_audit"
    else:
        _require(successor is not None and controller == custodian == successor == scenario["successor"]
                 and successor != opening_controller and snapshot["dispute"] == "enforced",
                 "legal execution lacks matching successor control and custody")
        outcome["outcome"] = "legal_execution"
    return outcome


def _observe_case(case):
    case = _object(case, "case")
    name = case["case"]
    _require(type(name) is str and bool(name), "missing case name")
    executor = _integer(case["executor"], "case executor")
    opening_controller = _pid(case["initial_controller"], "initial controller")
    opening = _audit(case["initial_pending_audit"])
    initial, changes = _scenarios(case)
    config = initial
    episodes, executions, captures, diversions, rows = {}, [], [], [], []
    journal_ids = set()
    previous_capture_count = 0
    source_rows = _array(case["rows"], "case rows")
    _require(bool(source_rows), "empty case")
    _require(set(changes).issubset(range(1, len(source_rows) + 1)), "off-horizon intervention")
    for tick, row in enumerate(source_rows, 1):
        _object(row, "tick")
        _require(type(row["tick"]) is int and row["tick"] == tick, "noncontiguous case ticks")
        _require(row["conservation"] is True, "source conservation flag is not true")
        snapshot = _object(row["state"], "state")
        _require(type(snapshot["last_tick"]) is int and snapshot["last_tick"] == tick,
                 "closing state tick mismatch")
        if tick in changes:
            config = changes[tick]
        due = opening if opening is not None and opening[1] <= tick else None
        focal_events = []
        foreign_custody = set()
        for event in _tick_stream(row, "events", tick):
            group = _integer(event["group"], "event group")
            if group == GROUP:
                focal_events.append(event)
            elif event["event"] == "executive_enforcement" and event.get("operation_spent", 0):
                foreign_custody.add(event.get("custody_account"))
        _require(f"person:{executor}" not in foreign_custody, "ambiguous cross-group operation custody")
        decision_events = [e for e in focal_events if e["event"] in DECISION_EVENTS]
        _require(len(decision_events) == 1, "expected one focal decision per tick")
        event = decision_events[0]

        journal = list(_tick_stream(row, "journal", tick))
        for entry in journal:
            entry_id = _integer(entry["id"], "journal id")
            _require(entry_id not in journal_ids, "duplicate journal id")
            journal_ids.add(entry_id)
        diversion_amounts, operation_amounts = _money_transfers(focal_events, journal, executor)
        decision = _decision(event, config, snapshot, due, opening_controller, executor, operation_amounts)
        controller, custodian = snapshot["actual_controller"], snapshot["treasury_custodian"]
        regime = decision["outcome"]
        capture_count = _integer(snapshot["capture_count"], "capture count")
        _require(capture_count == previous_capture_count + (regime == "capture"), "capture count mismatch")
        previous_capture_count = capture_count
        closing = _pending(row)
        remaining = None if due is not None and decision.get("successful", False) else opening
        if closing != remaining:
            _require(closing is not None and closing[1] == tick + 1
                     and any(account == f"person:{closing[0]}" for account, _ in diversion_amounts),
                     "unexpected group-0 pending audit transition")
        if due is not None:
            episode = episodes.setdefault(due, {"target": due[0], "effective_tick": due[1],
                                                "exposures": [], "legal_execution_tick": None})
            episode["exposures"].append({"tick": tick, "outcome": regime})
        if regime == "legal_execution":
            _require(episode["legal_execution_tick"] is None, "duplicate legal execution for due episode")
            episode["legal_execution_tick"] = tick
            executions.append({"target": due[0], "effective_tick": due[1],
                               "tick": tick, "installed": controller})
        for (destination, amount), count in sorted(diversion_amounts.items()):
            for _ in range(count):
                diversions.append({"tick": tick, "source": BANK, "destination": destination,
                                   "amount": amount, "snapshot_next_audit_effective_tick":
                                       closing[1] if closing is not None and closing != remaining
                                       and destination == f"person:{closing[0]}" else None})
        if regime == "capture":
            captures.append({"tick": tick, "displaced": opening_controller, "captor": controller,
                             "with_due_audit": due is not None})
        rows.append({"tick": tick, "opening_pending_audit": (
                         {"target": opening[0], "effective_tick": opening[1]} if opening else None),
                     "actual_controller": controller, "treasury_custodian": custodian, **decision})
        opening, opening_controller = closing, controller

    for execution in executions:
        start, installed = execution["tick"], execution["installed"]
        loss = next((row["tick"] for row in rows[start:]
                     if (row["actual_controller"], row["treasury_custodian"]) != (installed, installed)), None)
        execution.update(first_lost_tick=loss, right_censored=loss is None,
                         contiguous_joint_control_closes=(loss or (len(rows) + 1)) - start,
                         capture_at_first_loss=any(c["tick"] == loss for c in captures))

    return {
        "case": name, "horizon_tick": len(rows), "episode_count": len(episodes),
        "due_exposure_ticks": sum(len(e["exposures"]) for e in episodes.values()),
        "due_episode_exposure_outcomes": dict(Counter(
            item["outcome"] for episode in episodes.values() for item in episode["exposures"]
        )),
        "episodes": list(episodes.values()), "executions": executions, "captures": captures,
        "diversions": diversions, "focal_operation_spent": sum(row["operation_spent"] for row in rows),
        "ticks": rows,
    }


def observe(source):
    """Validate and summarize parsed, JSON-shaped v1 controls; use replay for pinned input."""
    try:
        _require(_object(source, "source")["schema"] == SOURCE_SCHEMA, "unsupported source schema")
        results = [_observe_case(case) for case in _array(source["cases"], "cases")]
        names = [case["case"] for case in results]
        _require(bool(names) and len(set(names)) == len(names), "missing or duplicate case name")
    except (KeyError, TypeError) as exc:
        raise ValueError(f"invalid trace schema: {exc}") from exc
    totals = {
        "cases": len(results),
        "due_episodes": sum(c["episode_count"] for c in results),
        "due_exposure_ticks": sum(c["due_exposure_ticks"] for c in results),
        "due_exposure_outcomes": dict(sum((Counter(c["due_episode_exposure_outcomes"])
                                          for c in results), Counter())),
        "legal_executions": sum(len(c["executions"]) for c in results),
        "captures": sum(len(c["captures"]) for c in results),
        "executions_right_censored": sum(e["right_censored"] for c in results for e in c["executions"]),
        "focal_operation_spent": sum(c["focal_operation_spent"] for c in results),
        "focal_diverted_amount": sum(d["amount"] for c in results for d in c["diversions"]),
        "focal_recorded_sanction_collection": 0,
        "focal_recorded_prepaid_wage": 0,
    }
    return {"group": GROUP, "totals": totals, "cases": results}


def replay(path=SOURCE):
    raw = Path(path).read_bytes()
    _require(sha256(raw).hexdigest() == SOURCE_SHA256, "frozen source SHA256 mismatch")
    return {
        "schema": "executive-enforcement-trace-observer/v1",
        "source": {"path": SOURCE.as_posix(), "sha256": SOURCE_SHA256, "bytes": len(raw)},
        "scope": [
            "Frozen constructed group-0 traces only; no new simulation, causal estimate, or population rate.",
            "Opening audit comes from declared initialization or previous closing group-0 audit; "
            "repeated identical due tickets add exposures, not episodes.",
            "Funded stand-down is a selected stand-down with accessible budget at least known operation "
            "cost; it does not prove a valid successor or infer motives.",
            "A legal execution is a successful due order with matching end-of-tick control and custody. "
            "Capture is separate. Contiguous retention includes installation tick; horizon retention is censored.",
            "The source reports controller and treasury custodian from the same society controller field; "
            "matching the two is not independent corroboration or evidence about split custody. "
            "The frozen trace contract assumes no split custody.",
            "Due audit targets must match the opening controller; stale-audit handling is not replayed.",
            "Focal decisions must record zero sanction collection and prepaid wage, with no matching journals. "
            "Only matching focal diversion and focal operation journals are counted; no net payoff, "
            "whole-world spending reconciliation, or inference of unrecorded transfers.",
        ],
        **observe(json.loads(raw)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, nargs="?", default=SOURCE)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(replay(args.input), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(result, end="")
    else:
        for protected in (args.input, SOURCE):
            aliases = (args.output.resolve() == protected.resolve() or
                       (args.output.exists() and protected.exists() and args.output.samefile(protected)))
            _require(not aliases, "output must not overwrite frozen input")
        args.output.write_text(result, encoding="utf-8")


if __name__ == "__main__":
    main()
