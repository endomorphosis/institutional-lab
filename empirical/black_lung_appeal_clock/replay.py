"""Sharp sample median bounds on synthetic panels honoring Figure 9 margins."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
STAGES = HERE / "stages.json"
REPORT = HERE / "report.json"


def weighted_median(values):
    """Integer-count middle order statistics, with even sample midpoint."""
    rows = sorted(values)
    n = sum(weight for _, weight in rows)
    if n <= 0 or any(type(w) is not int or w <= 0 for _, w in rows):
        raise ValueError("invalid frequencies")

    def rank(r):
        for value, weight in rows:
            if r < weight:
                return value
            r -= weight
        raise AssertionError("rank must lie in sample")

    return F(rank((n-1)//2) + rank(n//2), 2)


def pair(old, new):
    n, m = old["claims"], new["claims"]
    a, b = old["median_tenths"], new["median_tenths"]
    if any(type(x) is not int for x in (n, m, a, b)) or not (0 < 2*m < n and 0 < a < b):
        raise ValueError("endpoint constructions require a strict smaller subgroup and positive increasing medians")
    difference = b-a

    def panel(earlier_linked):
        groups = [dict(count=n-m, earlier=a, later=None),
                  dict(count=m, earlier=earlier_linked, later=b)]
        lag = b-earlier_linked
        assert lag >= 0
        assert weighted_median((g["earlier"], g["count"]) for g in groups) == a
        assert weighted_median((g["later"], g["count"]) for g in groups if g["later"] is not None) == b
        return dict(groups=groups, matched_median_tenths=lag,
                    fraction_above_difference=int(lag > difference))

    low, high = panel(b), panel(0)
    return dict(earlier=old["name"], later=new["name"], earlier_claims=n, later_claims=m,
                cumulative_difference_tenths=difference, matched_median_bounds_tenths=[0,b],
                fraction_above_difference_bounds=[0,1], witness_low=low, witness_high=high)


def replay(path=STAGES, html=None, figure=None):
    if (html is None) != (figure is None):
        raise ValueError("both official raw inputs are required")
    fixture = json.loads(Path(path).read_bytes())
    for file, key in ((html, "html_sha256"), (figure, "figure_sha256")):
        if file is not None and sha256(Path(file).read_bytes()).hexdigest() != fixture["source"][key]:
            raise ValueError(f"{key} mismatch")
    stages = fixture["stages"]
    return dict(pairs=[pair(a,b) for a,b in zip(stages[:-1], stages[1:], strict=True)])


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--html", type=Path)
    cli.add_argument("--figure", type=Path)
    args = cli.parse_args()
    print(json.dumps(replay(html=args.html, figure=args.figure), indent=2))
