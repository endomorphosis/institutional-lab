"""Exact pairwise covariance sensitivity for published treatment coefficients."""

from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROWS = ("wishes", "benefit", "use", "fair", "aspirations", "satisfaction", "labor", "money", "anything")
MULTIPLIER = F(49, 25)


def difference(base, adjusted):
    b1, s1 = base
    bj, sj = adjusted
    if any(type(x) is not int for x in (b1, s1, bj, sj)) or not (s1 > 0 and sj > 0):
        raise ValueError("expected exact integer points and positive standard errors")
    delta = bj - b1
    lower, upper = abs(s1-sj), s1+sj
    delta2 = delta**2
    threshold = (F(s1**2 + sj**2) - delta2 / MULTIPLIER**2) / (2*s1*sj)
    if delta2 > MULTIPLIER**2 * upper**2:
        category = "all"
    elif delta2 > MULTIPLIER**2 * lower**2:
        category = "some"
    else:
        category = "none"
    return dict(change_thousandths=delta, se_range_thousandths=[lower, upper],
                rho_strictly_greater_than=str(threshold), reference_crossing=category)


def build(source):
    if source["schema"] != 1 or set(source["rows"]) != set(ROWS):
        raise ValueError("expected registered table")
    result = {}
    counts = Counter()
    final = Counter()
    for name in ROWS:
        values = source["rows"][name]
        if len(values) != 7:
            raise ValueError("expected seven printed specifications")
        comparisons = [{"column": j, **difference(values[0], adj)}
                       for j, adj in enumerate(values[1:], 2)]
        counts.update(x["reference_crossing"] for x in comparisons)
        final.update([comparisons[-1]["reference_crossing"]])
        result[name] = dict(printed=values, comparisons=comparisons)
    keys = ("all", "some", "none")
    return dict(schema=1, multiplier=str(MULTIPLIER), rows=result,
                all_contrasts={k: counts[k] for k in keys},
                all_controls_contrasts={k: final[k] for k in keys},
                note="Pairwise covariance sensitivity with displayed inputs; not a coefficient test.")


def render():
    return (json.dumps(build(json.loads((HERE / "source.json").read_bytes())),
                      sort_keys=True, indent=2) + "\n").encode()


if __name__ == "__main__":
    if len(sys.argv) != 1:
        raise SystemExit("usage: python -m validation.plebiscite_robustness.assay")
    sys.stdout.buffer.write(render())
