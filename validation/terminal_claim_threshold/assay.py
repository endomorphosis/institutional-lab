"""Break-even terminal claim values on the pinned, realized diversion paths."""

from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[2] / "validation/settled_audit_factorial/report.json"
SOURCE_SHA256 = "316a6bd89fc2d9e9c1ad9fb887ee244cf2315ffb7365754eb5409dfda15a70c7"
DISCOUNTS = (Fraction(0), Fraction(1, 2), Fraction(3, 4), Fraction(9, 10),
             Fraction(19, 20), Fraction(1))
COMPONENTS = {"executive_stipend", "executive_diversion", "cash_dividend", "resident_rebate"}


def comparison(coefficients, discount):
    """Return cash gain, terminal weight, and tie value for a signed claim loss."""
    if not isinstance(discount, Fraction) or not 0 <= discount <= 1:
        raise ValueError("exact fractional discount in [0, 1] required")
    coefficients = tuple(coefficients)
    if not coefficients or any(type(c) is not int for c in coefficients):
        raise ValueError("nonempty integer cash timeline required")
    cash = sum((c * discount ** i for i, c in enumerate(coefficients)), Fraction(0))
    weight = discount ** len(coefficients)
    return {
        "dated_cash_gain": cash,
        "terminal_weight": weight,
        "terminal_claim_loss_at_tie": cash / weight if weight else None,
    }


def classify(cash, weight, lo, hi):
    """Rank the request robustly over a closed interval of signed claim losses."""
    if any(type(x) not in (int, Fraction) for x in (cash, weight, lo, hi)):
        raise ValueError("exact cash, weight, and interval required")
    if not 0 <= weight <= 1 or lo > hi:
        raise ValueError("invalid terminal weight or interval")
    worst, best = cash - weight * hi, cash - weight * lo
    if best < 0:
        return "restraint_strict_throughout"
    if worst > 0:
        return "request_strict_throughout"
    if best == worst == 0:
        return "tie_throughout"
    return "not_uniformly_strict"


def positions(condition):
    arms = condition["protocol"]["arms"]
    rows = condition["fixed_executive_receipt_timelines"]
    if len(arms) != len(rows) or condition["protocol"]["executive"] != 5:
        raise ValueError("different experiment or decision maker")
    book = {}
    for arm, timeline in zip(arms, rows):
        key = (arm["request"], arm["exit_gate"])
        if key in book or any(type(x) is not bool for x in key):
            raise ValueError("ambiguous policy cells")
        if [row["tick"] for row in timeline] != list(range(1, 8)):
            raise ValueError("expected onset and six follow-up ticks")
        for row in timeline:
            c = row["components"]
            if (set(c) != COMPONENTS or any(type(v) is not int or v < 0 for v in c.values())
                    or type(row["total"]) is not int or sum(c.values()) != row["total"]):
                raise ValueError("cash components do not reconcile")
        book[key] = tuple(row["total"] for row in timeline)
    if set(book) != {(r, g) for r in (False, True) for g in (False, True)}:
        raise ValueError("incomplete policy cells")
    return book


def report():
    raw = SOURCE.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("settled audit report differs from pinned input")
    conditions = json.loads(raw)["conditions"]
    if [cond["audit_effective"] for cond in conditions] != [False, True]:
        raise ValueError("unexpected audit conditions")

    groups = []
    for condition in conditions:
        book = positions(condition)
        for exit_gate in (False, True):
            control, request = book[False, exit_gate], book[True, exit_gate]
            coefficients = [b - a for a, b in zip(control, request)]
            groups.append({
                "audit_effective": condition["audit_effective"],
                "exit_gate": exit_gate,
                "request_minus_restraint_cash_by_tick": coefficients,
                "thresholds": [
                    {"discount": d, **comparison(coefficients, d)} for d in DISCOUNTS
                ],
            })
    audited_exit, = [row for row in groups if row["audit_effective"] and row["exit_gate"]]
    controls = [row for row in groups if row is not audited_exit]
    selective = []
    for i, d in enumerate(DISCOUNTS):
        # Diagnostic only: impose the SAME counterfactual terminal loss in all
        # four comparisons to isolate their different observed cash thresholds.
        def tie(row):
            return row["thresholds"][i]["terminal_claim_loss_at_tie"]

        lower, upper = (tie(audited_exit), min(map(tie, controls))) if d else (None, None)
        selective.append({
            "discount": d,
            "exclusive_lower_loss": lower,
            "exclusive_upper_loss": upper,
            "nonempty_selective_reversal_interval":
                lower is not None and lower < upper,
        })
    return {
        "source_sha256": SOURCE_SHA256,
        "timing": "Onset tick 1 has exponent 0; terminal value is at end of tick 7, exponent 7.",
        "scope": "Synthetic realized paths and exact break-even values, not valuation or empirical estimates.",
        "loss_definition": "Terminal title value under restraint minus under request; only post-window flows.",
        "conditions": groups,
        "common_loss_open_intervals_for_selective_reversal": selective,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
