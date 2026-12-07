"""Recount pure and split policy outcomes by literal recipient admissibility."""
import argparse
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
BUDGETS = (1, 8, 15, 27)


def check(ok):
    if not ok:
        raise ValueError("independent selection-allocation check failed")


def extract(raw):
    parent = HERE.parent / "nhs_transfer_funnel" / "sources.json"
    manifest = json.loads(parent.read_bytes())
    # Find this exact historical PDF regardless of the parent manifest's labels.
    pin = next(v for v in manifest.values() if v["local_name"] == raw.name)
    content = raw.read_bytes()
    check(len(content) == pin["bytes"] and sha256(content).hexdigest() == pin["sha256"])
    page = subprocess.check_output(
        ["pdftotext", "-layout", "-f", "25", "-l", "25", str(raw), "-"], text=True
    )
    m = re.search(r"received (\d+) requests.+?Capacity was identified for (\d+) patients and (\d+) of these patients accepted",
                  " ".join(page.split()))
    check(m is not None)
    return tuple(map(int, m.groups()))


@lru_cache(maxsize=None)
def admissible(n, responders, covered):
    # Populate served group with u responders and covered-u nonresponders.
    return frozenset(u for u in range(covered+1)
                     if u <= responders and covered-u <= n-responders)


def sign(x):
    return (x > 0) - (x < 0)


def literal(a, b, x, y, k):
    left, right = admissible(a, x, k), admissible(b, y, k)
    orientations = {sign(u-v) for u, v in product(left, right)}
    uniform = sign(b*x - a*y)
    # No need to list pairwise sums for each mixed policy: both component
    # count sets have attainable extrema and the strata are disjoint.
    per_split = []
    for j in range(k+1):
        sa, sb = admissible(a, x, j), admissible(b, y, k-j)
        per_split.append((min(sa)+min(sb), max(sa)+max(sb)))
    return left, right, orientations, uniform, per_split


def run(path):
    total, found, accepted = extract(path)
    a, b = found-accepted, total-found
    strata = dict(already_accepted=accepted, resolution_pool=a, new_match_pool=b)
    grids = []
    for k in BUDGETS:
        signs = Counter(dict.fromkeys(("-", "-0", "0", "0+", "+", "-0+"), 0))
        expected = Counter(dict.fromkeys(("-", "0", "+"), 0))
        better_upper = better_lower = 0
        for x, y in product(range(a+1), range(b+1)):
            l, r, orientations, uniform, per_split = literal(a, b, x, y, k)
            signs["".join("-0+"[u+1] for u in sorted(orientations))] += 1
            expected["-0+"[uniform+1]] += 1
            better_lower += max(v[0] for v in per_split) > max(min(l), min(r))
            better_upper += max(v[1] for v in per_split) > max(max(l), max(r))
        grids.append(dict(k=k, scenario_count=sum(signs.values()), realized_sign_counts=dict(signs),
                          uniform_expected_sign_counts=dict(expected),
                          split_strictly_improves_possible_count=better_upper,
                          split_strictly_improves_guaranteed_count=better_lower))
    worked = []
    for x, y in ((8, 10), (24, 174), (9, 60)):
        k = 15
        l, r, _, _, splits = literal(a, b, x, y, k)
        differences = {u-v for u, v in product(l, r)}
        worked.append(dict(k=k, x=x, y=y, resolution=[min(l), max(l)], new_match=[min(r), max(r)],
                           resolution_minus_new_match=[min(differences), max(differences)],
                           uniform_expected_difference=str(Fraction(k*x, a)-Fraction(k*y, b)),
                           best_guaranteed=max(v[0] for v in splits),
                           best_possible=max(v[1] for v in splits),
                           pure_best_guaranteed=max(min(l), min(r)),
                           pure_best_possible=max(max(l), max(r))))
    report = json.loads((HERE / "report.json").read_bytes())
    check(all(report[key] == expected for key, expected in
              (("strata", strata), ("grids", grids), ("worked", worked))))
    print(f"verified historical PDF: requests/capacity/acceptance={total}/{found}/{accepted}; "
          f"disjoint unresolved pools={a}/{b}")
    for row in grids:
        print(json.dumps(row, separators=(",", ":"), sort_keys=True))
    print("verified exact report: four budgets, three worked scenarios, all split allocations")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, required=True)
    run(cli.parse_args().source)
