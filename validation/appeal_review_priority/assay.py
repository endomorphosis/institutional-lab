"""Exact matched review-priority assay. See design.md for frozen scope."""

from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys


def potential_masses(p_a, p_b, joint):
    """Four valid common latent state masses in bool lexicographic order."""
    if not (0 <= p_a <= 1 and 0 <= p_b <= 1):
        raise ValueError("invalid marginal")
    if not max(0, p_a + p_b - 1) <= joint <= min(p_a, p_b):
        raise ValueError("joint outside Fréchet bounds")
    return (1 - p_a - p_b + joint, p_b - joint, p_a - joint, joint)


def arm(a_first, p_a, b_deadline, late_tie, r_a, r_b, loss, gain, masses):
    if b_deadline not in (0, 1) or late_tie not in ("exit", "wait"):
        raise ValueError("invalid deadline or tie policy")
    take_if_second = p_a < F(1, 2) or (p_a == F(1, 2) and late_tie == "exit")
    rows = []
    expected = dict.fromkeys(
        ("a_remedy", "b_remedy", "a_exit", "a_utility", "b_utility",
         "both_no_relief", "remedies", "margin"), F(0)
    )
    for (a_success, b_success), mass in zip(product((False, True), repeat=2), masses, strict=True):
        a_attempt = a_first or not take_if_second
        b_attempt = int(a_first) <= b_deadline
        a_remedy = a_attempt and a_success
        b_remedy = b_attempt and b_success
        a_exit = not a_success if a_first else take_if_second
        a_utility = 8 * a_remedy + 4 * a_exit
        b_utility = 8 * b_remedy
        margin = gain - r_a * a_remedy - r_b * b_remedy - loss * a_exit
        assert not (a_remedy and a_exit)
        values = {
            "a_remedy": a_remedy, "b_remedy": b_remedy, "a_exit": a_exit,
            "a_utility": a_utility, "b_utility": b_utility, "margin": margin,
        }
        rows.append({
            "a_potential": a_success, "b_potential": b_success, "mass": str(mass),
            "a_attempt": a_attempt, "b_attempt": b_attempt, **values,
        })
        values["both_no_relief"] = not (a_remedy or a_exit or b_remedy)
        values["remedies"] = a_remedy + b_remedy
        for key in expected:
            expected[key] += mass * values[key]
    margin = expected["margin"]
    action = "extract" if margin > 0 else "restrain" if margin < 0 else "tie"
    return {**{k: str(v) for k, v in expected.items()}, "action": action, "events": rows}


def report():
    rows = []
    transitions = dict.fromkeys(
        (f"{b}_to_{a}" for b, a in product(("extract", "restrain", "tie"), repeat=2)), 0
    )
    direction_counts = {k: [0, 0, 0] for k in (
        "a_remedy", "b_remedy", "a_exit", "a_utility", "b_utility",
        "total_resident_utility", "both_no_relief", "remedies", "margin",
    )}
    p_b = F(1, 2)
    for p_a in (F(1, 4), F(1, 2), F(3, 4)):
        joints = {
            "low": max(F(0), p_a + p_b - 1),
            "independent": p_a * p_b,
            "high": min(p_a, p_b),
        }
        for (joint_rule, joint), b_deadline, late_tie, r_a, r_b, loss, gain in product(
            joints.items(), (0, 1), ("exit", "wait"), (2, 6), (2, 6), (-2, 5), (3, 6)
        ):
            masses = potential_masses(p_a, p_b, joint)
            args = (p_a, b_deadline, late_tie, r_a, r_b, loss, gain, masses)
            a, b = arm(True, *args), arm(False, *args)
            transitions[f'{b["action"]}_to_{a["action"]}'] += 1
            for key, counts in direction_counts.items():
                if key == "total_resident_utility":
                    delta = F(a["a_utility"]) + F(a["b_utility"]) - F(b["a_utility"]) - F(b["b_utility"])
                else:
                    delta = F(a[key]) - F(b[key])
                counts[(delta > 0) - (delta < 0) + 1] += 1
            rows.append({
                "p_a": str(p_a), "joint": str(joint), "joint_rule": joint_rule,
                "b_deadline": b_deadline, "late_tie": late_tie,
                "r_a": str(r_a), "r_b": str(r_b), "loss": str(loss), "gain": str(gain),
                "a_first": a, "b_first": b,
            })
    return {
        "summary": {
            "rows": len(rows),
            "comparison_direction": "A first minus B first",
            "direction_bin_order": ["lower", "equal", "higher"],
            "direction_counts": direction_counts,
            "action_transitions_b_first_to_a_first": transitions,
        },
        "rows": rows,
    }


def render():
    return (json.dumps(report(), sort_keys=True, separators=(",", ":")) + "\n").encode()


if __name__ == "__main__":
    if len(sys.argv) == 1:
        sys.stdout.buffer.write(render())
    elif len(sys.argv) == 2:
        Path(sys.argv[1]).write_bytes(render())
    else:
        raise SystemExit("usage: python -m validation.appeal_review_priority.assay [output.json]")
