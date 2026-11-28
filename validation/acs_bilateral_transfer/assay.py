"""Retrospectively compare two 2023-only destination forecasts on 2024 ACS."""
from __future__ import annotations

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import io
import json
from pathlib import Path

from validation.acs_bilateral_2024 import assay as bilateral
from validation.acs_bilateral_brier.assay import paired_bounds

ROOT = Path(__file__).resolve().parent
WORKBOOK_URL = (
    "https://www2.census.gov/programs-surveys/demo/tables/geographic-mobility/"
    "2023/state-to-state-migration/State_to_State_Migration_Table_2023_T13.xlsx"
)
WORKBOOK_SHA256 = "2e33a91e0838abaff67de49e4299dfba72d6a59b5018bdd28d4ae963d93dd987"
TRAINING_SHA256 = "657efb8b49400786a25422b4064b63181559d5cf6e9a4d7c51e0f890b543c7b5"
TRAINING_TOTAL = 7_550_415
SCALE = 1_000_000


def replay_workbook(path):
    import openpyxl

    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != WORKBOOK_SHA256:
        raise ValueError("unexpected 2023 workbook hash")
    with io.BytesIO(data) as stream:
        book = openpyxl.load_workbook(stream, read_only=True, data_only=True)
        try:
            wide = list(book["Table"].values)
            lookup = list(book["tool_input"].values)
        finally:
            book.close()

    def fips(x):
        return bilateral.NAME_TO_CODE.get(x.strip()) if isinstance(x, str) else None

    xs = {k: fips(x) for k, x in enumerate(wide[6]) if fips(x) is not None}
    states = set(bilateral.CODES)
    if (len(xs) != len(states) or set(xs.values()) != states
            or wide[4][0] != "Current residence in"
            or any(wide[7][k:k+2] != ("Estimate", "MOE (±)") for k in xs)
            or lookup[0][:4] != ("Residence 1 Year Ago", "Current Residence", "Estimate", "MOE")):
        raise ValueError("unexpected 2023 workbook headers or orientation")
    primary, inbound, outbound = {}, {}, {}
    national = [row for row in wide if row[0] == "United States2"]
    if len(national) != 1 or national[0][7] != TRAINING_TOTAL:
        raise ValueError("unexpected national 2023 total")
    for k, origin in xs.items():
        outbound[origin] = national[0][k:k+2]
    for row in wide:
        dest = fips(row[0])
        if dest is None:
            continue
        if dest in inbound:
            raise ValueError("duplicate 2023 destination row")
        inbound[dest] = row[7:9]
        primary.update({(i, dest): row[k:k+2] for k, i in xs.items()})
    hidden, hidden_margins = {}, {}
    for row in lookup[1:]:
        origin, dest, estimate, moe = row[:4]
        i, j, margin_state = fips(origin), fips(dest), fips(row[5])
        if i is not None and j is not None:
            if (i, j) in hidden:
                raise ValueError("duplicate lookup route")
            hidden[i, j] = estimate, moe
        if margin_state is not None:
            if margin_state in hidden_margins:
                raise ValueError("duplicate lookup margin")
            hidden_margins[margin_state] = row[6:10]
    if (primary != hidden or set(primary) != {(i, j) for i in states for j in states}
            or hidden_margins != {s: inbound[s] + outbound[s] for s in states}):
        raise ValueError("wide and lookup 2023 tables disagree")
    rows = []
    for (i, j), cell in sorted(primary.items()):
        if i == j and cell == ("N/A", "N/A"):
            rows.append((i, j, "not_applicable", "", ""))
        elif i != j and all(type(x) is int and x >= 0 for x in cell):
            rows.append((i, j, "published", *cell))
        else:
            raise ValueError("2023 grid unexpectedly suppressed or malformed")
    normalized = bilateral.normalized_bytes(rows)
    _, out, inc = training_counts(normalized)
    if (out != {s: cell[0] for s, cell in outbound.items()}
            or inc != {s: cell[0] for s, cell in inbound.items()}):
        raise ValueError("2023 bilateral sums disagree with published margins")
    return normalized


def training_counts(data):
    grid = bilateral.read_grid(data)
    if any(cell is None for (i, j), cell in grid.items() if i != j):
        raise ValueError("2023 off-diagonal training grid must be fully reported")
    cells = {p: cell[0] for p, cell in grid.items() if cell is not None}
    out, inc = Counter(), Counter()
    for (i, j), v in cells.items():
        out[i] += v
        inc[j] += v
    if (set(out) != set(bilateral.CODES) or set(inc) != set(bilateral.CODES)
            or sum(out.values()) != TRAINING_TOTAL
            or min(out.values()) <= 0 or min(inc.values()) <= 0):
        raise ValueError("unexpected geography, total or empty training margin")
    return cells, out, inc


def apportion(weights, scale):
    """Integer largest remainders, ties by ascending two-character FIPS."""
    if (type(scale) is not int or scale <= 0 or not weights
            or any(type(w) is not int or w < 0 for w in weights.values())
            or sum(weights.values()) <= 0):
        raise ValueError("positive scale and nonnegative integer weight vector required")
    total = sum(weights.values())
    split = {j: divmod(w * scale, total) for j, w in weights.items()}
    result = {j: v[0] for j, v in split.items()}
    leftover = scale - sum(result.values())
    for j in sorted(split, key=lambda k: (-split[k][1], k))[:leftover]:
        result[j] += 1
    if sum(result.values()) != scale:
        raise ArithmeticError("forecast mass was not preserved")
    return result


def predictions(data):
    """Read only the 2023 export; construct both complete 50-way forecasts."""
    cells, out, inc = training_counts(data)
    a, b = {}, {}
    for i in sorted(out):
        support = sorted(set(inc) - {i})
        for dest, weights in ((a, {j: cells[i, j] for j in support}),
                              (b, {j: inc[j] for j in support})):
            dest.update({(i, j): w for j, w in apportion(weights, SCALE).items()})
    return a, b


def build_report(raw_workbook=None):
    train = (ROOT / "routes_2023.csv").read_bytes()
    if sha256(train).hexdigest() != TRAINING_SHA256:
        raise ValueError("2023 training export integrity failure")
    if raw_workbook is not None and replay_workbook(raw_workbook) != train:
        raise ValueError("2023 workbook replay differs from training export")
    a, b = predictions(train)
    forecast_hash = sha256(json.dumps(
        [[i, j, a[i, j], b[i, j]] for i, j in sorted(a)], separators=(",", ":")
    ).encode("ascii")).hexdigest()

    data = bilateral.load_normalized(bilateral.ROOT / "routes.csv")
    grid = bilateral.read_grid(data)
    margins, total = bilateral.published_margins()
    out, inc = ({i: m[k] for i, m in margins.items()} for k in ("outbound", "inbound"))
    contrast = paired_bounds(grid, out, inc, a, b, SCALE)
    if SCALE % 50:
        raise ValueError("uniform anchor is not on the fixed probability grid")
    uniform = {p: SCALE // 50 for p in a}
    anchor = Fraction(49, 50)
    results = {"persistence_minus_pooled": contrast}
    for name, forecast in (("persistence", a), ("pooled", b)):
        results[name] = tuple(anchor + x for x in paired_bounds(
            grid, out, inc, forecast, uniform, SCALE))
    cells, _, _ = training_counts(train)
    return {
        "schema": "institutional-lab/acs-bilateral-transfer/v1",
        "design": "Retrospective comparison: 2023-only predictions, already released 2024 target",
        "training": {"year": 2023, "total": TRAINING_TOTAL,
                     "published_zero_routes": sum(x == 0 for x in cells.values()),
                     "normalized_sha256": TRAINING_SHA256, "workbook_url": WORKBOOK_URL,
                     "workbook_sha256": WORKBOOK_SHA256},
        "target": {"year": 2024, "total": total, "route_sha256": bilateral.NORMALIZED_SHA256,
                   "margin_sha256": bilateral.SOURCE_SHA256},
        "forecast": {"scale": SCALE, "rows": len(out), "cells_per_method": len(a),
                     "canonical_pair_sha256": forecast_hash},
        "conditional_pooled_brier_lo_hi": {k: [str(x) for x in v] for k, v in results.items()},
        "uniform_brier": str(anchor),
        "persistence_beats_pooled_for_every_completion": contrast[1] < 0,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook-2023", type=Path, help="replay pinned source using openpyxl")
    args = parser.parse_args()
    print(json.dumps(build_report(args.workbook_2023), sort_keys=True, separators=(",", ":")))
