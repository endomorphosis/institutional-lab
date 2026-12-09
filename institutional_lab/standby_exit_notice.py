"""Exact opt-in experiment: a standby seat and an independently expiring offer."""

from fractions import Fraction
from itertools import product
import json

QUARTERS = tuple(Fraction(i, 4) for i in range(1, 5))
LEDGERS = ((6, 4, 6, 6), (6, 4, -6, 6), (6, 4, 6, -6), (6, 4, 0, 0))
CHOICES = ("stay", "direct_c", "standby_b")
MARKS = ("x_to_b", "y_to_b", "y_to_c")


def expected_routes(tapes, action, can_use_c, notice, deadline):
    """Count probability-weighted final admissions, not reservations or invitations."""
    if type(can_use_c) is not bool:
        raise ValueError("availability must be boolean")
    if type(notice) is not int or type(deadline) is not int or min(notice, deadline) < 0:
        raise ValueError("notice and deadline must be nonnegative integer ticks")
    if action not in CHOICES or (action == "direct_c" and not can_use_c):
        raise ValueError("unavailable action")
    xb = yb = yc = Fraction(0)
    for (x_ready, y_ready), mass in tapes.items():
        if x_ready:
            xb += mass
        if not y_ready:
            continue
        if action == "direct_c":
            yc += mass
        elif action == "standby_b":
            if not x_ready:
                yb += mass
            elif can_use_c and notice <= deadline:
                yc += mass
    return xb, yb, yc


def matched_case(px, py, overlap, can_use_c, notice, deadline=1):
    """Compare Y's whole contingent choices made without knowing X's readiness."""
    px, py, overlap = map(Fraction, (px, py, overlap))
    if not (0 <= px <= 1 and 0 <= py <= 1 and
            max(Fraction(0), px + py - 1) <= overlap <= min(px, py)):
        raise ValueError("infeasible joint readiness")
    tapes = {
        (False, False): 1 - px - py + overlap,
        (False, True): py - overlap,
        (True, False): px - overlap,
        (True, True): overlap,
    }
    outcomes = {}
    for action in CHOICES:
        if action == "direct_c" and not can_use_c:
            continue
        xb, yb, yc = expected_routes(tapes, action, can_use_c, notice, deadline)
        outcomes[action] = {
            **dict(zip(MARKS, (xb, yb, yc))),
            "b_use": xb + yb,
            "exits": xb + yb + yc,
            "y_utility": 10 * yb + 4 * yc,
        }
    # Y's score is P(Y ready) times conditional utility; comparison needs
    # no division and makes all choices tie if Y can never act.
    score = lambda action: outcomes[action]["y_utility"]
    exclusive = tuple(a for a in outcomes if a != "standby_b")
    exclusive_best = tuple(a for a in exclusive if score(a) == max(map(score, exclusive)))
    standby_best = tuple(a for a in outcomes if score(a) == max(map(score, outcomes)))
    return outcomes, exclusive_best, standby_best


def owner_margin(outcome, ledger):
    gain, *losses = ledger
    return gain - sum(outcome[k] * loss for k, loss in zip(MARKS, losses, strict=True))


def _ready_design():
    for px, py in product(QUARTERS, repeat=2):
        laws = {}
        for label, q in (("lower", max(Fraction(0), px + py - 1)),
                         ("independent", px * py), ("upper", min(px, py))):
            laws.setdefault(q, []).append(label)
        for q, labels in laws.items():
            yield px, py, q, labels


def report():
    rows = []
    counts = dict.fromkeys(("paired_choices", "paired_ledgers", "rising_b_falling_exits",
                            "restrict_to_extract", "extract_to_restrict"), 0)
    for (px, py, overlap, labels), has_c, notice in product(
            _ready_design(), (False, True), (0, 1, 2)):
        arms, exclusive, standby = matched_case(px, py, overlap, has_c, notice)
        pairs = []
        for e, s in product(exclusive, standby):
            delta_b = arms[s]["b_use"] - arms[e]["b_use"]
            delta_exits = arms[s]["exits"] - arms[e]["exits"]
            assert delta_b >= 0  # X gets the same priority in both arms.
            margins = [(owner_margin(arms[e], l), owner_margin(arms[s], l))
                       for l in LEDGERS]
            counts["paired_choices"] += 1
            counts["paired_ledgers"] += len(margins)
            counts["rising_b_falling_exits"] += int(delta_b > 0 and delta_exits < 0)
            counts["restrict_to_extract"] += sum(a < 0 < b for a, b in margins)
            counts["extract_to_restrict"] += sum(b < 0 < a for a, b in margins)
            pairs.append({"exclusive": e, "with_standby": s, "delta_b_use": delta_b,
                          "delta_exits": delta_exits, "owner_margins": margins})
        rows.append({"px": px, "py": py, "overlap": overlap, "law_labels": labels,
                     "c_available": has_c, "notice": notice, "outcomes": arms,
                     "exclusive_best": exclusive, "standby_best": standby, "pairs": pairs})
    return {"schema": "standby-exit-notice-v1", "c_deadline": 1,
            "ledger_fields": ("gain", *MARKS), "ledgers": LEDGERS,
            "scope": "exact synthetic matched admissions conditional on extraction",
            "policy_rows": len(rows), "counts": counts, "rows": rows}


def main():
    print(json.dumps(report(), default=str, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
