"""Common-support diagnostics for coded kin succession after natural death."""

from collections import defaultdict
from fractions import Fraction as F
import json

from .natural_ends import evaluate as validate_terminal, load
from .ruler_records import load_extract

WINDOWS = (None, 100, 50, 25)


def compare(terminal, records, window):
    if window is not None and (type(window) is not int or window < 1):
        raise ValueError("window must be positive or None")
    strata = defaultdict(lambda: [[], []])
    for row in records:
        death, kin = terminal.get((row.polity, row.reign), (0, 0))
        if death:
            start = row.last // window * window if window else None
            strata[row.polity, start][row.final_primogeniture].append(kin)
    support = []
    for (polity, start), (no, yes) in sorted(strata.items()):
        if no and yes:
            weight = F(len(no) * len(yes), len(no) + len(yes))
            gap = F(sum(yes), len(yes)) - F(sum(no), len(no))
            support.append(dict(polity=polity, calendar_start=start, n=[len(no), len(yes)],
                                kin=[sum(no), sum(yes)], weight=weight, gap=gap))

    def combine(rows):
        weight = sum(r["weight"] for r in rows)
        return sum(r["weight"] * r["gap"] for r in rows) / weight if weight else None

    polities = sorted({r["polity"] for r in support})
    return dict(strata=len(strata), shared_strata=len(support), shared_polities=len(polities),
                shared_counts=[sum(r["n"][i] for r in support) for i in range(2)],
                outside_shared_counts=[sum(len(v[i]) for v in strata.values()) -
                                       sum(r["n"][i] for r in support) for i in range(2)],
                weighted_label_1_minus_0=combine(support), detail=support,
                leave_one_polity_out={p: combine([r for r in support if r["polity"] != p])
                                      for p in polities})


def evaluate(terminal, records):
    records = tuple(records)
    audit = validate_terminal(terminal, records)
    rates = audit["natural_death_successor_by_archived_terminal_primogeniture_label"]
    return dict(natural_deaths=sum(r["n"] for r in rates.values()),
                pooled_label_1_minus_0=rates["1"]["close_family_share"] -
                                       rates["0"]["close_family_share"],
                variants={("polity" if window is None else f"polity_x_{window}"):
                          compare(terminal, records, window) for window in WINDOWS})


if __name__ == "__main__":
    print(json.dumps(evaluate(load(), load_extract()), indent=2, sort_keys=True, default=str))
