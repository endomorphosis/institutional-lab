"""Independent finite readiness-atom oracle for Run 498."""
from collections import Counter
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json


LEDGERS = ((6, 4, 6, 6), (6, 4, -6, 6), (6, 4, 6, -6), (6, 4, 0, 0))
P = tuple(F(i, 4) for i in range(1, 5))
PLANS = ("stay", "direct", "standby")


def atoms(px, py, overlap):
    # Four counterfactual events, including zero-mass states, defined by
    # the two marginals plus the intersection.
    return zip(product((False, True), repeat=2),
               (1 - px - py + overlap, py - overlap, px - overlap, overlap))


def literal(px, py, both, has_c, notice, plan, ledger):
    gain, loss_xb, loss_yb, loss_yc = ledger
    result = Counter()
    for (x_ready, y_ready), weight in atoms(px, py, both):
        b_slot = "X" if x_ready else None
        c_slot = None
        if y_ready and plan == "direct" and has_c:
            c_slot = "Y"
        if y_ready and plan == "standby":
            if b_slot is None:
                b_slot = "Y"
            elif has_c and notice <= 1:
                c_slot = "Y"
        xb, yb, yc = b_slot == "X", b_slot == "Y", c_slot == "Y"
        current = dict(x_b=xb, y_b=yb, y_c=yc, x_exit=xb,
                       y_exit=yb or yc, b_utilization=xb or yb,
                       total_exits=xb + yb + yc, y_utility=10 * yb + 4 * yc,
                       owner_margin=gain - loss_xb * xb - loss_yb * yb - loss_yc * yc)
        for key, value in current.items():
            result[key] += weight * value
    m = result["owner_margin"]
    return dict(result, owner_action="extract" if m > 0 else "restrain" if m < 0 else "tie")


def cases():
    laws = ("lower", "independent", "upper")
    for px, py in product(P, repeat=2):
        law_index = {}
        for label, mass in zip(laws, (max(F(0), px + py - 1), px * py, min(px, py)), strict=True):
            law_index.setdefault(mass, []).append(label)
        for both, labels in law_index.items():
            for notice, have_c, ledger in product(range(3), (False, True), LEDGERS):
                runs = {plan: literal(px, py, both, have_c, notice, plan, ledger)
                        for plan in PLANS if have_c or plan != "direct"}
                exclusive_plan = "direct" if have_c else "stay"
                best = max(v["y_utility"] for v in runs.values())
                yield ((px, py, both, notice, have_c, ledger), tuple(labels),
                       (exclusive_plan, runs[exclusive_plan]),
                       {plan: v for plan, v in runs.items() if v["y_utility"] == best})


def proof_of_arithmetic():
    entries = list(cases())
    assert len(entries) == 816
    assert len({key for key, *_ in entries}) == 816
    transitions = Counter()
    directions = Counter()
    for key, _, (_, base), offered in entries:
        _, _, _, notice, have_c, ledger = key
        for plan, actual in offered.items():
            transitions[(base["owner_action"], actual["owner_action"])] += 1
            d = actual["total_exits"] - base["total_exits"]
            directions[(d > 0) - (d < 0)] += 1
            assert actual["y_utility"] >= base["y_utility"]
            if notice <= 1 and have_c:
                assert d == 0
            if ledger[2:] == (0, 0):
                assert actual["owner_margin"] == base["owner_margin"]
    assert sum(directions.values()) == sum(transitions.values()) == 1016
    return entries, directions, transitions


def check_report(path):
    report = json.loads(path.read_bytes())
    rows, direction, transitions = proof_of_arithmetic()
    arms = {"stay": "stay", "direct": "direct_c", "standby": "standby_b"}
    display = dict(b_use="b_utilization", exits="total_exits", x_to_b="x_b",
                   y_to_b="y_b", y_to_c="y_c", y_utility="y_utility")
    expected = {}
    deltas = {}
    for key, labels, (no_plan, no), best in rows:
        px, py, overlap, notice, have_c, ledger = key
        rowid = str(px), str(py), str(overlap), notice, have_c
        if rowid not in expected:
            pre = {}
            for plan in PLANS:
                if plan != "direct" or have_c:
                    v = literal(px, py, overlap, have_c, notice, plan, ledger)
                    pre[arms[plan]] = {k: str(v[a]) for k, a in display.items()}
            expected[rowid] = dict(px=str(px), py=str(py), overlap=str(overlap), notice=notice,
                                   c_available=have_c, law_labels=list(labels), outcomes=pre,
                                   exclusive_best=[arms[no_plan]],
                                   standby_best=[arms[p] for p in best],
                                   pairs=[dict(exclusive=arms[no_plan], with_standby=arms[p],
                                               delta_b_use=str(v["b_utilization"] - no["b_utilization"]),
                                               delta_exits=str(v["total_exits"] - no["total_exits"]),
                                               owner_margins=[]) for p, v in best.items()])
        for target, v in zip(expected[rowid]["pairs"], best.values(), strict=True):
            target["owner_margins"].append([str(no["owner_margin"]), str(v["owner_margin"])])
        deltas[rowid] = len(best)
    if report["c_deadline"] != 1 or report["ledgers"] != [list(x) for x in LEDGERS]:
        raise ValueError("cutoff or ledgers changed")
    if len(report["rows"]) != len(expected) or report["policy_rows"] != len(expected):
        raise ValueError("missing/extra physical rows")
    for observed in report["rows"]:
        rowid = tuple(observed[k] for k in ("px", "py", "overlap", "notice", "c_available"))
        want = expected.pop(rowid)
        if observed != want:
            raise ValueError((rowid, [k for k in want if observed.get(k) != want[k]]))
    assert not expected
    count_pairs = sum(deltas.values())
    rising_b_falling_exits = sum(
        1 for key, _, (_, base), offered in rows if key[-1] == LEDGERS[0]
        for a in offered.values()
        if a["b_utilization"] > base["b_utilization"] and a["total_exits"] < base["total_exits"]
    )
    want = dict(paired_choices=count_pairs, paired_ledgers=count_pairs * len(LEDGERS),
                extract_to_restrict=transitions[("extract", "restrain")],
                restrict_to_extract=transitions[("restrain", "extract")],
                rising_b_falling_exits=rising_b_falling_exits)
    if report["counts"] != want:
        raise ValueError((report["counts"], want))
    print("Independent readiness-atom replay: 204 physical rows, 254 paired choices, "
          "1016 paired ledger comparisons and every losing-action endpoint verified.")


if __name__ == "__main__":
    check_report(Path(__file__).with_name("report.json"))
