"""Hide route cells from the IRS matched-return table and bound direction."""
import argparse
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

SOURCE = "https://www.irs.gov/statistics/soi-tax-stats-migration-data-2022-2023"
GUIDE = "https://www.irs.gov/pub/irs-soi/2223inpublicmigdoc.pdf"
FILES = {
    "out": ("stateoutflow2223.csv", "59d594df259ecb5b97ec832f8e4069bca4b8fce56e989d44ce511f3151332ceb"),
    "in": ("stateinflow2223.csv", "ea95debe27153e2a60aeb67e386250ad67d3ebe7ce226e02b540ca9b7ab01d73"),
}
FIPS = ("06", "41", "53")
STATES = ("California", "Oregon", "Washington")
HERE = Path(__file__).resolve().parent


def matrix(rows):
    data = {}
    for r in rows:
        pair = r["y1_statefips"], r["y2_statefips"]
        if all(f in FIPS for f in pair):
            count = int(r["n1"])
            if pair in data or count < 0:
                raise ValueError("duplicate or invalid route count")
            data[pair] = count
    if len(data) != 9:
        raise ValueError("missing route, including within-state retention")
    return tuple(tuple(data[i, j] for j in FIPS) for i in FIPS)


def verify_raw(outflow, inflow):
    pinned = matrix(csv.DictReader((HERE / "irs2223_extract.csv").read_text().splitlines()))
    for key, path in (("out", outflow), ("in", inflow)):
        raw = Path(path).read_bytes()
        if sha256(raw).hexdigest() != FILES[key][1]:
            raise ValueError("unexpected raw IRS file digest")
        if matrix(csv.DictReader(raw.decode("utf-8-sig").splitlines())) != pinned:
            raise ValueError("IRS source and retained extract disagree")
    return pinned


def _margins(row, col, gross):
    row, col = tuple(row), tuple(col)
    if (len(row) != 3 or len(col) != 3 or type(gross) is not int or gross < 0
            or any(type(n) is not int or n < gross for n in row + col)
            or sum(row) != sum(col)):
        raise ValueError("need equal total stocks and each input stock at least gross count")
    return row, col, (0, row[1] - col[1], col[0] - row[0])


def witness(row, col, gross, k):
    """Construct a table with AB net difference k or reject impossible k."""
    row, _, offsets = _margins(row, col, gross)
    if type(k) is not int:
        raise ValueError("route differences must be integers")
    d = [k + c for c in offsets]
    remainder = gross - sum(map(abs, d))
    if remainder < 0 or remainder % 2:
        raise ValueError("route differences violate gross count or parity")
    t = [[0] * 3 for _ in range(3)]
    for i, value in enumerate(d):
        j = (i + 1) % 3
        t[i][j], t[j][i] = max(value, 0), max(-value, 0)
    t[0][1] += remainder // 2
    t[1][0] += remainder // 2
    for i in range(3):
        t[i][i] = row[i] - sum(t[i])
    return t


def bounds(row, col, gross):
    """Sharp support after hiding directed cells and retaining both margins."""
    row, col, offsets = _margins(row, col, gross)
    lo, hi = -gross, gross
    # Sum of absolute differences equals the maximum of these eight forms.
    for signs in product((-1, 1), repeat=3):
        slope = sum(signs)
        rhs = gross - sum(s * c for s, c in zip(signs, offsets))
        if slope > 0:
            hi = min(hi, rhs // slope)
        else:
            lo = max(lo, -((-rhs) // slope))
    # Absolute values preserve parity, so k has a known parity.
    parity = (gross - sum(offsets)) % 2
    lo += (parity - lo) % 2
    hi -= (hi - parity) % 2
    if lo > hi:
        return None
    return {"min": 3 * lo + sum(offsets), "max": 3 * hi + sum(offsets),
            "step": 6, "support_size": (hi - lo) // 2 + 1,
            "min_witness": witness(row, col, gross, lo),
            "max_witness": witness(row, col, gross, hi)}


def report():
    t = matrix(csv.DictReader((HERE / "irs2223_extract.csv").read_text().splitlines()))
    row, col = tuple(map(sum, t)), tuple(map(sum, zip(*t)))
    plus = sum(t[i][(i + 1) % 3] for i in range(3))
    minus = sum(t[(i + 1) % 3][i] for i in range(3))
    gross = plus + minus
    return {
        "scope": "IRS matched tax returns, both reported addresses within the specified trio",
        "source": SOURCE, "guide": GUIDE, "source_files_and_sha256": FILES,
        "order": STATES, "matched_returns": t, "origin_totals": row, "destination_totals": col,
        "gross_between_state": gross,
        "forward_and_reverse_matches": [plus, minus],
        "observed_directional_difference": plus - minus,
        "sharp_support_without_route_cells": bounds(row, col, gross),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--verify-raw", nargs=2, metavar=("OUTFLOW", "INFLOW"))
    a = p.parse_args()
    if a.verify_raw:
        verify_raw(*a.verify_raw)
    print(json.dumps(report(), indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
