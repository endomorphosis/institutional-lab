"""Literal two-tick replay of the locked appeal-priority assay's public report."""
from collections import Counter
from fractions import Fraction
import argparse
import gzip
from itertools import product
import json
from pathlib import Path


def tick_replay(queue, a_potential, b_potential, masses, *, p_a, deadline,
                late_tie, r_a, r_b, loss, gain):
    """Serve the queue with its fixed assignments; process A's expiry at tick 0."""
    present = {"a": True, "b": True}
    potential = {"a": a_potential, "b": b_potential}
    attempted = dict.fromkeys(present, False)
    delivered = dict.fromkeys(present, False)
    public = dict.fromkeys(present, 0)
    owner = gain
    for tick, claimant in enumerate(queue):
        before_deadline = tick <= (1 if claimant == "a" else deadline)
        if present[claimant] and before_deadline:
            attempted[claimant] = True
            if potential[claimant]:
                delivered[claimant] = True
                public[claimant] = 8
                owner -= {"a": r_a, "b": r_b}[claimant]
        if tick == 0 and not delivered["a"]:
            value_to_wait = 0 if attempted["a"] else 8 * p_a
            if value_to_wait < 4 or (value_to_wait == 4 and late_tie == "exit"):
                present["a"] = False
                public["a"] = 4
                owner -= loss

    return {
        "a_potential": a_potential, "b_potential": b_potential,
        "mass": str(masses[a_potential, b_potential]),
        "a_attempt": attempted["a"], "b_attempt": attempted["b"],
        "a_remedy": delivered["a"], "b_remedy": delivered["b"],
        "a_exit": not present["a"],
        "a_utility": public["a"], "b_utility": public["b"], "margin": owner,
    }


def independent_arm(queue, masses, **settings):
    events = [tick_replay(queue, a, b, masses, **settings)
              for a, b in product((False, True), repeat=2)]
    expected = Counter()
    for event in events:
        mass = Fraction(event["mass"])
        for key in ("a_remedy", "b_remedy", "a_exit", "a_utility", "b_utility", "margin"):
            expected[key] += mass * event[key]
        expected["both_no_relief"] += mass * (
            not event["a_remedy"] and not event["a_exit"] and not event["b_remedy"])
        expected["remedies"] += mass * (event["a_remedy"] + event["b_remedy"])
    action = ("restrain" if expected["margin"] < 0 else
              "extract" if expected["margin"] > 0 else "tie")
    return {"events": events, **{key: str(value) for key, value in expected.items()},
            "action": action}


def enumerate_grid():
    return product(
        (Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)),
        ("low", "independent", "high"), (0, 1), ("exit", "wait"),
        (2, 6), (2, 6), (-2, 5), (3, 6),
    )


def exact_compare(observed, expected, context):
    # JSON serialization also distinguishes Boolean flags from numeric 0/1.
    if json.dumps(observed, sort_keys=True) != json.dumps(expected, sort_keys=True):
        raise ValueError(f"{context}: differs from literal chronology")


def check(report_path):
    with gzip.open(report_path, "rt", encoding="utf-8") as file:
        report = json.load(file)
    remaining = set(enumerate_grid())
    ranks = ("lower", "equal", "higher")
    outcomes = ("extract", "restrain", "tie")
    transitions = {f"{start}_to_{finish}": 0
                   for start, finish in product(outcomes, repeat=2)}
    keys = ("a_exit", "a_remedy", "a_utility", "b_remedy", "b_utility",
            "both_no_relief", "margin", "remedies", "total_resident_utility")
    rankings = {key: Counter() for key in keys}
    for row in report["rows"]:
        p_a, rule = Fraction(row["p_a"]), row["joint_rule"]
        settings = dict(
            p_a=p_a, deadline=row["b_deadline"], late_tie=row["late_tie"],
            **{key: int(row[key]) for key in ("r_a", "r_b", "loss", "gain")},
        )
        point = (p_a, rule, settings["deadline"], settings["late_tie"],
                 settings["r_a"], settings["r_b"], settings["loss"], settings["gain"])
        if point not in remaining:
            raise ValueError(f"duplicate or out-of-domain row: {point}")
        remaining.remove(point)
        half = Fraction(1, 2)
        both = {"low": max(0, p_a - half), "independent": p_a / 2,
                "high": min(p_a, half)}[rule]
        masses = {(True, True): both, (True, False): p_a - both,
                  (False, True): half - both, (False, False): half - p_a + both}
        exact_compare(row["b_deadline"], int(settings["deadline"]), (point, "deadline"))
        for key in ("r_a", "r_b", "loss", "gain"):
            exact_compare(row[key], str(settings[key]), (point, key))
        exact_compare(row["p_a"], str(p_a), (point, "p_a"))
        exact_compare(row["joint"], str(both), (point, "joint"))
        expected = {}
        for name, queue in (("a_first", ("a", "b")), ("b_first", ("b", "a"))):
            expected[name] = independent_arm(queue, masses, **settings)
            exact_compare(row[name], expected[name], (point, name))
        a_first, b_first = expected["a_first"], expected["b_first"]
        transitions[f"{b_first['action']}_to_{a_first['action']}"] += 1
        for arm in expected.values():
            arm["total_resident_utility"] = (Fraction(arm["a_utility"]) +
                                             Fraction(arm["b_utility"]))
        for key in keys:
            first, second = Fraction(a_first[key]), Fraction(b_first[key])
            rankings[key]["lower" if first < second else
                          "higher" if first > second else "equal"] += 1
    if remaining:
        raise ValueError(f"{len(remaining)} locked-grid rows missing")
    exact_compare(report["summary"], {
        "action_transitions_b_first_to_a_first": transitions,
        "comparison_direction": "A first minus B first",
        "direction_bin_order": list(ranks),
        "direction_counts": {key: [counts[rank] for rank in ranks]
                             for key, counts in rankings.items()},
        "rows": len(report["rows"]),
    }, "summary")
    return len(report["rows"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("report", type=Path, nargs="?",
                     default=Path(__file__).with_name("report.json.gz"))
    args = cli.parse_args()
    pairs = check(args.report)
    print(f"Independent tick replay: {pairs} matched pairs, {pairs * 8} arm-events and summary verified.")
