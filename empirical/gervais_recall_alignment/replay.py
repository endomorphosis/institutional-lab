"""Sharp mayor/council alignment contrasts from the pinned Gervais margins."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

from empirical.gervais_recall_joint.replay import replay as read_margins

REPORT = Path(__file__).with_name("report.json")


def make_witness(yes, no, blanks, low):
    """Build an artificial table for one extremal allocation of Yes marks."""
    m, *council = yes
    outside = no[0] + blanks[0]
    if low:
        # Saturate council Yes capacity outside the mayor-Yes group.
        residual = [x - outside for x in council]
        hits = (sum(residual) - m + 1) // 2
        singles = [x - hits for x in residual]
        if min(hits, *singles) < 0 or hits + sum(singles) > m:
            raise ValueError("pinned lower-bound construction failed")
        inside = [7] * hits + [1] * singles[0] + [2] * singles[1] + [4] * singles[2]
        inside += [0] * (m - len(inside))
        other = [7] * outside
    else:
        # Include as many Yes marks as possible within mayor-Yes, put
        # only single marks in the complement. This fixture has just
        # one missing column entry inside the mayor-Yes group.
        deficits = [max(0, m - x) for x in council]
        surplus = [max(0, x - m) for x in council]
        if sum(deficits) > m or sum(surplus) > outside:
            raise ValueError("pinned upper-bound construction failed")
        inside = [7] * (m - sum(deficits)) + [6] * deficits[0] + [5] * deficits[1] + [3] * deficits[2]
        other = [1] * surplus[0] + [2] * surplus[1] + [4] * surplus[2]
        other += [0] * (outside - len(other))

    labels = "Y" * m + "N" * no[0] + "U" * blanks[0]
    ballots = [[label] + ["Y" if (mask >> j) & 1 else "N" for j in range(3)]
               for label, mask in zip(labels, inside + other, strict=True)]
    for j, blank_count in enumerate(blanks[1:], 1):
        for row in ballots:
            if not blank_count:
                break
            if row[j] == "N":
                row[j] = "U"
                blank_count -= 1
        if blank_count:
            raise ValueError("cannot restore council undervote margin")
    return dict(sorted(Counter("".join(row) for row in ballots).items()))


def component_hits(table):
    flags = {s: sum(v for row, v in table.items() if row[0] == s and row[1:].count("Y") >= 2)
             for s in "YNU"}
    return dict(mayor_yes=flags["Y"], mayor_non_yes=flags["N"] + flags["U"], mayor_no=flags["N"])


def replay():
    raw = read_margins()
    n, yes, no, blanks = (raw[key] for key in ("returned_ballots", "yes", "no", "undervotes"))
    m, other = yes[0], n - yes[0]
    x = max(0, (sum(yes[1:]) - m - 3 * other + 1) // 2)
    denominations = dict(mayor_yes=m, mayor_non_yes=other, mayor_no=no[0])
    components = {k: dict(denominator=d, lower=x if k == "mayor_yes" else 0, upper=d)
                  for k, d in denominations.items()}
    lower, upper = [make_witness(yes, no, blanks, low) for low in (True, False)]
    for table, locus in ((lower, "lower"), (upper, "upper")):
        for j in range(4):
            observed = [sum(v for row, v in table.items() if row[j] == c) for c in "YNU"]
            if observed != [yes[j], no[j], blanks[j]]:
                raise ValueError("witness does not reproduce the three reported margins")
        for key, hits in component_hits(table).items():
            is_low = (locus == "lower") == (key == "mayor_yes")
            if hits != components[key]["lower" if is_low else "upper"]:
                raise ValueError("witness does not attain the asserted contrast bound")
    contrast = dict(lower=str(Fraction(x, m) - 1), upper="1")
    return dict(returned_ballots=n, yes=yes, no=no, undervotes=blanks, threshold=2,
                components=components, contrasts=dict(non_yes=contrast, explicit_no=contrast.copy()),
                witnesses=dict(lower=lower, upper=upper))


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
