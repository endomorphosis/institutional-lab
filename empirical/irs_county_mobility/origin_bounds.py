"""Bound a common odds shock with heterogeneous outside county origins."""
import argparse
import csv
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

from empirical.irs_county_mobility import benchmark, open_policy

HERE = Path(__file__).parent
DOMESTIC = frozenset(
    "01 02 04 05 06 08 09 10 11 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 "
    "28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 "
    "55 56".split()
)


def county(code):
    return (len(code) == 5 and code.isascii() and code.isdecimal()
            and code[:2] in DOMESTIC and code[2:] != "000")


def source_rows(path, direction, expected_hash, panel):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected_hash:
        raise ValueError(f"Unexpected {direction} source checksum")
    major, minor = ("y1", "y2") if direction == "outflow" else ("y2", "y1")
    expected = [f"{year}_{geo}fips" for year in (major, minor) for geo in ("state", "county")]
    diagonal, links = {}, {}
    with path.open(encoding="latin-1", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames or reader.fieldnames[:4] != expected or "n1" not in reader.fieldnames:
            raise ValueError(f"Unexpected {direction} source layout")
        for row in reader:
            x, y = (row[expected[0]]+row[expected[1]], row[expected[2]]+row[expected[3]])
            origin, dest = (x, y) if direction == "outflow" else (y, x)
            if origin in panel or not county(origin):
                continue
            if dest == origin:
                target, key = diagonal, origin
            elif dest in panel:
                target, key = links, (origin, dest)
            else:
                continue
            n = int(row["n1"])
            if key in target or n < 20:
                raise ValueError(f"Conflicting or suppressed detailed {direction} row: {key}")
            target[key] = n
    return diagonal, links


def exterior_bounds(total, matched, k):
    """Each pair is a distinct origin's focal flow and same-county diagonal."""
    if type(total) is not int or total < 0 or not isinstance(k, Q) or not 0 < k < 1:
        raise ValueError("Expected a nonnegative flow and exact odds multiplier in (0,1)")
    matched = tuple(matched)
    for flow, stays in matched:
        if type(flow) is not int or type(stays) is not int or flow <= 0 or stays < 0:
            raise ValueError("Invalid matched flow or diagonal")
    covered = sum(flow for flow, _ in matched)
    remainder = total-covered
    if remainder < 0:
        raise ValueError("Visible flow exceeds external arrival total")
    upper = remainder + sum(k*flow*(flow+stays)/(k*flow+stays) for flow, stays in matched)
    return dict(covered=covered, remainder=remainder, lower=k*total, upper=upper)


def classify(lower, upper):
    if lower > 0:
        return "extract"
    if upper < 0:
        return "reform"
    return "sign_not_certified"


def evaluate(out_path, in_path):
    design = json.loads((HERE/"design.json").read_text())
    development = json.loads(open_policy.DEVELOPMENT.read_text())
    counties, hashes = development["counties"], development["source_sha256"]
    if any(hashes[d] != info["sha256"] for d, info in design["sources_2022_2023"].items()):
        raise ValueError("Development fixture and frozen design disagree")
    if benchmark.extract(out_path, in_path, expected=hashes) != development:
        raise ValueError("Development panel does not reproduce from the raw files")
    diagonals, links = source_rows(out_path, "outflow", hashes["outflow"], counties)
    other, in_links = source_rows(in_path, "inflow", hashes["inflow"], counties)
    if diagonals != other or links != in_links:
        raise ValueError("Detailed IRS directional copies disagree")
    outside_diagonal_floor = sum(diagonals.values())
    baseline = open_policy.complete(counties, 0)
    premium = Q(3, 200)
    runs = []
    for focal in sorted(counties):
        matched = [(n, diagonals[origin]) for (origin, dest), n in links.items()
                   if dest == focal and origin in diagonals]
        total = counties[focal]["incoming"]["outside"]
        original = open_policy.metrics(baseline, focal)["focal_end"]
        for k in (Q(1, 2), Q(9, 10)):
            ext = exterior_bounds(total, matched, k)
            at_floor = open_policy.metrics(
                open_policy.shift(open_policy.complete(counties, outside_diagonal_floor), focal, k), focal)
            inside = at_floor["focal_end"]-at_floor["focal_outside_arrivals"]
            gap = lambda a: (1+premium)*(inside+a) - original
            county_lo, county_hi = gap(ext["lower"]), gap(ext["upper"])
            pooled_lo, pooled_hi = gap(ext["lower"]), gap(at_floor["focal_outside_arrivals"])
            runs.append(dict(focal=focal, multiplier=k, exterior_baseline=total,
                             matched_origins=len(matched),
                             coverage_fraction=Q(ext["covered"], total),
                             exterior_bounds=ext,
                             county_heterogeneous_gap=[county_lo, county_hi],
                             county_heterogeneous_choice=classify(county_lo, county_hi),
                             national_pooled_gap=[pooled_lo, pooled_hi],
                             national_pooled_choice=classify(pooled_lo, pooled_hi)))
    return dict(schema="institutional-lab/irs-outside-origin-bounds/v1",
                source_sha256=hashes, outside_diagonal_floor=outside_diagonal_floor,
                outside_diagonal_count=len(diagonals), agreeing_visible_routes=len(links),
                premium=premium, runs=runs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("outflow", type=Path)
    parser.add_argument("inflow", type=Path)
    a = parser.parse_args()
    print(json.dumps(evaluate(a.outflow, a.inflow), indent=2, sort_keys=True, default=str))
