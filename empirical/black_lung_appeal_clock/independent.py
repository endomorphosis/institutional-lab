"""Reproduce the GAO stage-margin bounds with literal synthetic claim panels."""
import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
from statistics import median

HERE = Path(__file__).resolve().parent
HTML = "2ead27cd207df290bf7ad10f13d497a91e8249e86ee7f3443df5ad8f4ec51ca2"
FIGURE = "d00c1b387d928029d6a63014362507e74e0f152e39534c018a7a1ddf836d81d0"
# Read directly from the official graphic, not the staged fixture.
VISUAL = ((52256, 7), (3876, 34), (1276, 49), (59, 67))


def check(ok):
    if not ok:
        raise ValueError("independent GAO clock audit mismatch")


def median_exact(values):
    return median(list(map(Fraction, values)))


def panel(a, b, n, m, match_time):
    # The M reached claims are a strict minority of the initial N.
    # Their early time can move to either endpoint while the remainder
    # are all at time a, preserving both central positions.
    early = [match_time]*m + [a]*(n-m)
    late = [b]*m
    check(len(early) == n and len(late) == m)
    check(median_exact(early) == a and median_exact(late) == b)
    check(all(0 <= low <= high for low, high in zip(early[:m], late, strict=True)))
    lag = [high-low for low, high in zip(early[:m], late, strict=True)]
    return median_exact(lag), Fraction(sum(v > b-a for v in lag), m)


def verify_raw(html, figure):
    if html:
        raw = html.read_bytes()
        check(sha256(raw).hexdigest() == HTML)
        body = re.sub("<[^>]+>", "", raw.decode("utf-8"))
        caption = " ".join(body.split())
        for phrase in ("closed claims that were filed from January 2013 to mid-August 2024",
                       "the claim had been withdrawn at any stage",
                       "years from claim filing to each stage were calculated for claims that reached that specific stage"):
            check(phrase in caption)
    if figure:
        check(sha256(figure.read_bytes()).hexdigest() == FIGURE)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--html", type=Path)
    cli.add_argument("--figure", type=Path)
    args = cli.parse_args()
    verify_raw(args.html, args.figure)
    source = json.loads((HERE / "stages.json").read_bytes())
    check(source["source"]["html_sha256"] == HTML and source["source"]["figure_sha256"] == FIGURE)
    stages = source["stages"]
    check(tuple((r["claims"], r["median_tenths"]) for r in stages) == VISUAL)
    report = json.loads((HERE / "report.json").read_bytes())
    for i, (row, (_, a), (_, b)) in enumerate(zip(report["pairs"], VISUAL[:-1], VISUAL[1:], strict=True)):
        n, m = VISUAL[i][0], VISUAL[i+1][0]
        check(0 < a < b and 0 < 2*m < n)
        low, low_tail = panel(a, b, n, m, b)
        high, high_tail = panel(a, b, n, m, 0)
        # 0 <= matched lag <= that claim's cumulative late time implies
        # componentwise and sorted-order bounds, hence midpoint median
        # at most the median of those exact same late observations.
        expected = dict(earlier=stages[i]["name"], later=stages[i+1]["name"],
                        earlier_claims=n, later_claims=m, cumulative_difference_tenths=b-a,
                        matched_median_bounds_tenths=[int(low), int(high)],
                        fraction_above_difference_bounds=[int(low_tail), int(high_tail)])
        check(all(row[k] == v for k,v in expected.items()))
    print("verified Figure 9 counts and printed medians: 52256/0.7, 3876/3.4, 1276/4.9, 59/6.7")
    print("literal paired panels: 3 consecutive pairs, 6 endpoints, exact midpoint medians and strict exceedance")


if __name__ == "__main__":
    main()
