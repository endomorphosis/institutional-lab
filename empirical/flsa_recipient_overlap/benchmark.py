"""Conditional recipient set bounds and separate dollar arithmetic for published FLSA rows."""

import argparse
import csv
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
import os
from pathlib import Path
import re

MANIFEST = Path(__file__).with_name("sources.json")
MANIFEST_SHA256 = "8bd1dee508057981fcf4f30b28451fe7b48001874590e4fd7344db749c466760"
YEARS = tuple(range(2025, 2012, -1))
CATEGORIES = ("minimum_wage", "overtime", "retaliation", "tip_related")
LABELS = {
    "Total FLSA Back Wages": ("dollars", "total"),
    "Total Employees Receiving FLSA Back Wages": ("employee_counts", "total"),
}
for key, title in zip(CATEGORIES, ("Minimum Wage", "Overtime", "Retaliation", "Tip Related"), strict=True):
    LABELS["Back Wages for " + title + " Violations"] = ("dollars", key)
    LABELS["Employees Receiving Back Wages for " + title + " Violations"] = ("employee_counts", key)
MONEY = re.compile(r"\$?((?:[0-9]+|[1-9][0-9]{0,2}(?:,[0-9]{3})+))(?:\.([0-9]{1,2}))?")


def _pins(path, digest, size=None):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest or (size is not None and len(raw) != size):
        raise ValueError(f"source byte pin mismatch: {path.name}")
    return raw


def _typed_value(kind, name, year, raw):
    raw = raw.strip()
    if raw == "-" and (kind, name) == ("employee_counts", "tip_related"):
        return None
    match = MONEY.fullmatch(raw)
    if match is None:
        raise ValueError("unexpected printed numeric token")
    whole, frac = match.groups()
    whole = int(whole.replace(",", ""))
    if kind == "dollars":
        return 100*whole + (int(frac.ljust(2, "0")) if frac is not None else 0)
    if frac is not None:
        raise ValueError("employee counts cannot contain decimals")
    if raw.startswith("$") and (year != 2022 or name not in CATEGORIES[:3]):
        raise ValueError("unexpected currency symbol in employee row")
    return whole


def parse_csv(raw):
    rows = list(csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True))
    if (len(rows) != 2+len(LABELS) or any(len(row) != 1+len(YEARS) for row in rows)
            or rows[0] != ["Fair Labor Standards Act (FLSA)", *([""]*len(YEARS))]
            or rows[1] != ["", *[f"FY {year}" for year in YEARS]]):
        raise ValueError("unexpected pinned FLSA CSV layout")
    report = {year: {"dollars": {}, "employee_counts": {}, "source_notes": {}} for year in YEARS}
    found = set()
    for row in rows[2:]:
        label = row[0].strip()
        if label not in LABELS or label in found:
            raise ValueError("unexpected or duplicate source row label")
        found.add(label)
        kind, name = LABELS[label]
        for year, value in zip(YEARS, row[1:], strict=True):
            cell = _typed_value(kind, name, year, value)
            report[year][kind][name] = cell
            if kind == "employee_counts" and (cell is None or value.strip().startswith("$")):
                notes = report[year]["source_notes"]
                notes.setdefault("count_cells_with_nonstandard_display", {})[name] = value.strip()
    return report


def _validate_counts(n, a, b, r, t):
    if any(type(x) is not int or x < 0 for x in (n, a, b, r)) or (
            t is not None and (type(t) is not int or t < 0)):
        raise ValueError("recipient counts must be nonnegative integers (tip may be missing)")


def pair_bounds(n, a, b):
    """Only two margins within the assumed shared total; no union assumption."""
    if any(type(x) is not int or x < 0 for x in (n, a, b)):
        raise ValueError("recipient counts must be nonnegative integers")
    if max(a, b) > n:
        return None
    return [max(0, a+b-n), min(a, b)]


def exhaustive_bounds(n, a, b, r, t):
    """Limit overlap to values permitting A∪B∪R∪T to fill the total universe."""
    _validate_counts(n, a, b, r, t)
    if max(a, b, r) > n or (t is not None and t > n):
        return {"status": "infeasible_category_exceeds_assumed_total", "interval": None}
    if t is None:
        return {"status": "not_evaluated_missing_tip_count", "interval": None}
    lo, hi = max(0, a+b-n), min(a, b, a+b+r+t-n)
    if lo > hi:
        return {"status": "infeasible_exhaustive_union", "interval": None}
    return {"status": "feasible_under_exhaustive_union", "interval": [lo, hi]}


def _pair_witness(n, a, b, k):
    return {"neither": n-a-b+k, "minimum_wage_only_of_pair": a-k,
            "overtime_only_of_pair": b-k, "both": k}


def exhaustive_witness(n, a, b, r, t, k):
    """Produce aggregate integer atoms without listing or identifying any employee."""
    answer = exhaustive_bounds(n, a, b, r, t)["interval"]
    if answer is None or type(k) is not int or not answer[0] <= k <= answer[1]:
        raise ValueError("overlap is infeasible for the assumed exhaustive union")
    # Bit i records membership of CATEGORIES[i] in one of 16 disjoint atoms.
    atoms = [0]*16
    atoms[:4] = n-a-b+k, a-k, b-k, k
    uncovered = atoms[0]
    out_r = min(r, uncovered)
    out_t = uncovered-out_r
    atoms[0], atoms[4], atoms[8] = 0, out_r, out_t

    def add(bit, pending):
        # Add each residual membership at most once per atom's individual.
        for mask in range(1, 16):
            if not mask & bit:
                moved = min(pending, atoms[mask])
                atoms[mask] -= moved
                atoms[mask | bit] += moved
                pending -= moved
        if pending:
            raise ArithmeticError("cannot fill covered residual memberships")

    add(4, r-out_r)
    add(8, t-out_t)
    got = tuple(sum(n_i for mask, n_i in enumerate(atoms) if mask & (1 << i)) for i in range(4))
    if sum(atoms) != n or atoms[0] != 0 or got != (a, b, r, t) or sum(atoms[i] for i in (3, 7, 11, 15)) != k:
        raise ArithmeticError("constructed atoms do not reproduce margins")
    return {str(mask): n_i for mask, n_i in enumerate(atoms) if n_i}


def _scenario(c):
    n = c["total"]
    a, b, r, t = (c[k] for k in CATEGORIES)
    pair = pair_bounds(n, a, b)
    exhaustive = exhaustive_bounds(n, a, b, r, t)
    if pair is None:
        common = {"status": "infeasible_pair_category_exceeds_assumed_total", "interval": None}
    elif r > n or (t is not None and t > n):
        common = {"status": "infeasible_other_category_exceeds_assumed_total", "interval": None}
    else:
        common = {"status": "feasible_under_common_total", "interval": pair}
        common["pair_endpoint_witnesses"] = {label: _pair_witness(n, a, b, k)
                                             for label, k in zip(("lower", "upper"), pair, strict=True)}
    if exhaustive["interval"] is not None:
        exhaustive["endpoint_atom_witnesses"] = {label: exhaustive_witness(n, a, b, r, t, k)
                                                  for label, k in zip(("lower", "upper"), exhaustive["interval"], strict=True)}
    for result in (common, exhaustive):
        interval = result["interval"]
        result["share_of_assumed_total_interval"] = [str(Fraction(k, n)) for k in interval] if interval and n else None
        result["distinct_minimum_wage_or_overtime_interval"] = (
            [a+b-interval[1], a+b-interval[0]] if interval is not None else None
        )
    return {"common_deduplicated_total_non_exhaustive": common,
            "four_reported_categories_exhaust_assumed_total": exhaustive}


def _year(row):
    wages, employees = row["dollars"], row["employee_counts"]
    parts = sum(wages[k] for k in CATEGORIES)
    return {
        "employee_counts_as_published": employees,
        "source_notes": row["source_notes"],
        "conditional_minimum_wage_overtime_intersection": _scenario(employees),
        "dollar_accounting": {
            "amount_cents_as_published": wages, "four_category_sum_cents": parts,
            "published_total_minus_four_category_sum_cents": wages["total"]-parts,
        },
    }


def build(csv_path):
    manifest = json.loads(_pins(MANIFEST, MANIFEST_SHA256))
    pin = manifest["raw_csv"]
    raw = _pins(Path(csv_path), pin["sha256"], pin["bytes"])
    years = {year: _year(row) for year, row in parse_csv(raw).items()}
    dollar_nonzero = [year for year, row in years.items()
                      if row["dollar_accounting"]["published_total_minus_four_category_sum_cents"]]
    return {
        "schema": "institutional-lab/flsa-recipient-overlap-v1",
        "source": manifest,
        "normalized_source_manifest_sha256": MANIFEST_SHA256,
        "fiscal_years": years,
        "audit_counts": {
            "years": len(years),
            "years_with_missing_tip_employee_count": [y for y, t in years.items()
                                                      if t["employee_counts_as_published"]["tip_related"] is None],
            "nonzero_dollar_residual_years": dollar_nonzero,
        },
        "atom_witness_mask_bit_order_from_least_significant": list(CATEGORIES),
        "scope": [
            "Published annual administrative margins only, not person-level recipient identities.",
            "Both bounds assume the published annual total is a deduplicated count of one common recipient universe "
            "and each named category count is a set size in it. Those assumptions are not established by this CSV.",
            "The second bound additionally assumes exactly the four listed categories cover that universe. Its endpoints "
            "have integer witnesses under these assumptions, not published linked records. An incoherent conditional model "
            "would not prove anything about the underlying recipient universe.",
            "A pinned CSV dash is not zero or a basis for computing an exact four-count interval. HTML display conventions "
            "are not substituted into the CSV. The FY2022 three spurious currency symbols are interpreted using the count row labels.",
            "Dollars are parsed as exact printed cents. Agreement or disagreement between dollar rows says nothing here "
            "about recipient overlap, person deduplication, or exhaustiveness. No enforcement prevalence, amount for overlap, or causal effect.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--output", type=Path, help="write a new file instead of stdout")
    args = parser.parse_args()
    if args.output is not None and os.path.lexists(args.output):
        parser.error("refusing to overwrite an existing file")
    output = json.dumps(build(args.csv), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(output, end="")
    else:
        with args.output.open("x", encoding="utf-8") as f:
            f.write(output)


if __name__ == "__main__":
    main()
