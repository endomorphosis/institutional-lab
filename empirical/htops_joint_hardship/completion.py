"""Bound the HTOPS joint-minus-product gap under unrestricted item completion."""

from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

SOURCE = Path(__file__).with_name("report.json")
SOURCE_SHA = "9ea0bf70fde158243356fe45224c8dd1340b2a4d675297b63424c06a7c5a3d9a"
ORDER = tuple(product(("no", "yes", "missing"), repeat=2))
BINARY = tuple(product(("no", "yes"), repeat=2))


def gap(weights):
    a, b, c, d = (weights[key] for key in BINARY)
    total = sum(weights.values())
    return F(a*d-b*c, total**2)


def complete(cells, maximize, split=None):
    """Extreme single-missing assignments and a clipped balanced double split.

    split is the mass assigned to the first of two eligible target cells.
    None chooses the optimal fractional split; use 0 or the entire mass
    for a completion that does not split any observed response pattern.
    """
    out = {k: F(cells[k]) for k in BINARY}
    for observed in ("no", "yes"):
        fill = observed if maximize else ("no" if observed == "yes" else "yes")
        out[fill, observed] += cells["missing", observed]
        out[observed, fill] += cells[observed, "missing"]
    first, second = ((BINARY[0], BINARY[3]) if maximize else (BINARY[1], BINARY[2]))
    m = cells["missing", "missing"]
    if split is None:
        split = min(F(m), max(F(0), (out[second] + m - out[first]) / 2))
    if not 0 <= split <= m:
        raise ValueError("split exceeds double-missing mass")
    out[first] += split
    out[second] += m - split
    return out, split


def receipt_row(outcome, maximize):
    table, split = outcome
    return {
        "completed_scaled_weight": {"/".join(k): v for k, v in table.items()},
        "single_missing_completed": "concordant" if maximize else "discordant",
        "double_missing_first_cell": "no/no" if maximize else "no/yes",
        "double_missing_weight_to_first_cell": split,
        "joint_minus_product": gap(table),
    }


def build(data):
    if sha256(data).hexdigest() != SOURCE_SHA:
        raise ValueError("expected pinned nine-cell HTOPS aggregate")
    source = json.loads(data)
    if source["schema"] != "institutional-lab/htops-joint-hardship/v1":
        raise ValueError("unexpected prior aggregate schema")
    rows = source["response_cells"]
    keys = {"/".join(k) for k in ORDER}
    if set(rows) != keys:
        raise ValueError("expected all nine response patterns")
    cells = {k: rows["/".join(k)]["weight_scaled"] for k in ORDER}
    if (any(type(n) is not int or n < 0 for n in cells.values())
            or sum(cells[k] for k in BINARY) <= 0):
        raise ValueError("invalid aggregate response weights")
    paired = gap({k: cells[k] for k in BINARY})
    lower, upper = (receipt_row(complete(cells, maximize), maximize) for maximize in (False, True))
    m = cells["missing", "missing"]
    atomic = [
        receipt_row(complete(cells, max_, split), max_)
        for max_, split in product((False, True), (0, m))
    ]
    lowest, highest = (f(atomic, key=lambda r: r["joint_minus_product"]) for f in (min, max))
    lo, hi = lower["joint_minus_product"], upper["joint_minus_product"]
    if not lo <= lowest["joint_minus_product"] <= highest["joint_minus_product"] <= hi:
        raise ArithmeticError("whole-pattern witnesses outside fractional bounds")
    return {
        "schema": "institutional-lab/htops-hardship-completion/v1",
        "source_aggregate_sha256": SOURCE_SHA,
        "source_zip_sha256": source["source_zip_sha256"],
        "released_respondent_records": source["eligible_n"],
        "paired_respondent_records": source["paired_n"],
        "paired_gap": paired,
        "fractional_mass_extrema": {"lower": lower, "upper": upper},
        "whole_pattern_witnesses": {"lower": lowest, "upper": highest},
        "fractional_bounds_certify_strict_positive_gap": lo > 0,
        "both_gap_signs_attainable_with_whole_household_completions":
            lowest["joint_minus_product"] < 0 < highest["joint_minus_product"],
        "scope": "fixed released household weights; no unit-nonresponse adjustment or confidence interval",
    }


def main():
    print(json.dumps(build(SOURCE.read_bytes()), default=str, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
