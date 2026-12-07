"""Deterministic holding-deposit clocks; not a legal compliance evaluator."""
from collections import Counter
import argparse
from itertools import product
import json
from pathlib import Path

W, RENT, NOTICE, DISPATCH, DEADLINE, GAIN = 100, 160, 9, 9, 12, 3
CLOCKS = ((11, 11), (11, 12), (11, 13), (13, 13))
DESIRES = ((False, False), (False, True), (True, True))


def assess(hold, price, offered, inclusive, wants, loss, clock):
    """Evaluate one fixed scenario. A refund claim becomes cash only on settlement."""
    post, clear = clock
    if not (0 <= hold <= W and 4 * hold <= RENT and 0 <= price and 0 <= loss
            and NOTICE <= DISPATCH <= post <= clear):
        raise ValueError("outside the holding-deposit fixture")
    timely = clear <= DEADLINE if inclusive else clear < DEADLINE
    outstanding = 0 if timely else hold
    cash = W - outstanding
    affordable = price <= cash
    exits = [offered and affordable and desire for desire in wants]
    paid = [price if exit_ else 0 for exit_ in exits]
    return {
        "notice": NOTICE if hold else None,
        "dispatch": DISPATCH if hold else None,
        "postal": post if hold else None,
        "spendable": clear if hold else None,
        "full_refund": hold,
        "outstanding": outstanding,
        "available": cash,
        "affordable": affordable,
        "exit": exits,
        "paid": paid,
        "remaining": [cash - amount for amount in paid],
        "margin": GAIN - loss * (int(exits[1]) - int(exits[0])),
    }


def preference(margin):
    return "extract" if margin > 0 else "restrain" if margin < 0 else "tie"


def build():
    rows = []
    transitions = Counter()
    cash_changes = [0, 0]
    exit_changes = [0, 0]
    for hold, price, offered, inclusive, wants, loss in product(
        (0,20,40), (40,60,80,100,120), (False,True), (False,True), DESIRES, (0,2,3,5)
    ):
        scenarios = [assess(hold,price,offered,inclusive,wants,loss,c) for c in CLOCKS]
        early, _, late, _ = scenarios
        transitions[f"{preference(early['margin'])}->{preference(late['margin'])}"] += 1
        cash_changes[0] += early["available"] != late["available"]
        cash_changes[1] += early["affordable"] != late["affordable"]
        for i in range(2):
            exit_changes[i] += early["exit"][i] != late["exit"][i]
        rows.append(dict(hold=hold, price=price, offered=offered, inclusive=inclusive,
                         wants=wants, loss=loss, scenarios=scenarios))
    return dict(wallet=W, rent=RENT, gain=GAIN, deadline=DEADLINE, clocks=CLOCKS,
                summary=dict(before_to_late_transitions=dict(transitions),
                             cash_changes=cash_changes, exit_changes=exit_changes), rows=rows)


def encode(report):
    """Deterministic line format: one header then one row per setting."""
    head = {k:v for k,v in report.items() if k != "rows"}
    def item(data):
        return json.dumps(data, sort_keys=True, separators=(",",":")) + "\n"
    return item(head) + "".join(item(row) for row in report["rows"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--output", required=True, type=Path)
    p.parse_args().output.write_text(encode(build()), encoding="utf-8")
