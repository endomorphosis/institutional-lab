"""Estimate NYC for-rent stock by joint bedroom and asking-rent codes."""
import argparse
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import file_digest
import json
from pathlib import Path


SOURCES = {
    "all_units": ("allunits_puf_23.csv", "afee0ffbba8cc59369c18dac90a733c16517af181a5da5f5f245141fcd14da02"),
    "vacant": ("vacant_puf_23.csv", "ebd0313c9a5414c278da67808bc4676fe644ae3db2aa2478c7a77274f8e98dc5"),
}
WEIGHTS = ("FW", *(f"FW{i}" for i in range(1, 81)))
D = Decimal


@dataclass(frozen=True)
class Unit:
    bedrooms: int
    rent_band: int
    bedroom_allocated: bool
    rent_allocated: bool
    weights: tuple[Decimal, ...]


def index_rows(rows):
    indexed = {}
    for row in rows:
        key = row["CONTROL"]
        if not key or key in indexed:
            raise ValueError("missing or duplicate CONTROL")
        indexed[key] = row
    return indexed


def join(all_units, vacant):
    """Cross-check the public-use join and both copies of all 81 weights."""
    universe = index_rows(all_units)
    v = index_rows(vacant)
    if any(r["OCC"] not in ("1", "2", "3") for r in universe.values()):
        raise ValueError("unexpected occupancy code")
    if set(v) != {key for key, r in universe.items() if r["OCC"] in ("2", "3")}:
        raise ValueError("incomplete or inconsistent vacant roster")

    output = []
    for key, row in v.items():
        u = universe[key]
        rent = row["ASKINGRENT"]
        if u["OCC"] == "3":
            if rent != "-2":
                raise ValueError("asking rent coded outside the rental vacancy universe")
            continue
        if rent not in ("1", "2") or u["BEDROOMS"] not in tuple("0123456"):
            raise ValueError("unexpected public category in the for-rent universe")
        b_flag, r_flag = u["I_BEDROOMS"], row["I_ASKINGRENT"]
        if b_flag not in ("0", "1") or r_flag not in ("0", "1"):
            raise ValueError("unexpected allocation flag")
        weights = tuple(D(row[w]) for w in WEIGHTS)
        if any(not x.is_finite() or x < 0 for x in weights) or weights[0] <= 0:
            raise ValueError("expected finite nonnegative weights with positive FW")
        if weights != tuple(D(u[w]) for w in WEIGHTS):
            raise ValueError("unit weights disagree across the PUF tables")
        output.append(Unit(int(u["BEDROOMS"]), int(rent), b_flag == "1", r_flag == "1", weights))
    return output


def total_weights(units):
    return tuple(sum(col, D(0)) for col in zip((D(0),) * len(WEIGHTS), *(r.weights for r in units), strict=True))


def estimate(values):
    if len(values) != len(WEIGHTS):
        raise ValueError("one full and exactly 80 replicate estimates required")
    point = values[0]
    se = (sum((p - point) ** 2 for p in values[1:]) / 20).sqrt()
    return {key: round(float(val), 4) for key, val in (
        ("estimate", point), ("se", se), ("normal95_low", point - D("1.96") * se),
        ("normal95_high", point + D("1.96") * se),
    )}


def count(units):
    return {"sample_n": len(units), **estimate(total_weights(units))}


def analyze(units):
    total = total_weights(units)
    if any(x <= 0 for x in total):
        raise ValueError("positive full and replicate rental vacancy denominators required")
    low = [r for r in units if r.rent_band == 1]
    out = {}
    for minimum in (1, 2, 3):
        size = [r for r in units if r.bedrooms >= minimum]
        compatible = [r for r in size if r.rent_band == 1]
        certain = [r for r in compatible if not r.bedroom_allocated and not r.rent_allocated]
        possible = [r for r in units if (r.bedrooms >= minimum or r.bedroom_allocated)
                    and (r.rent_band == 1 or r.rent_allocated)]
        out[str(minimum)] = {
            "size_only": count(size),
            "joint_lower_rent_band": count(compatible),
            "size_only_excluded_by_rent_band": count([r for r in size if r.rent_band == 2]),
            "joint_share_of_all_vacant_for_rent_pct": estimate(tuple(
                100 * n / d for n, d in zip(total_weights(compatible), total)
            )),
            "allocation_sensitivity_units_fixed_FW": [
                round(float(total_weights(rows)[0]), 4) for rows in (certain, possible)
            ],
        }
    return {
        "schema": "institutional-lab/nychvs-rental-fit-2023/v1",
        "universe": "2023 NYC Housing and Vacancy Survey public use, OCC=2 vacant available for rent",
        "sources_sha256": {key: digest for key, (_, digest) in SOURCES.items()},
        "pooled": count(units),
        "lower_rent_band_only": count(low),
        "bedroom_allocation_flag_n": sum(r.bedroom_allocated for r in units),
        "rent_allocation_flag_n": sum(r.rent_allocated for r in units),
        "minimum_bedrooms": out,
    }


def read_source(path, key):
    with path.open("rb") as raw:
        if file_digest(raw, "sha256").hexdigest() != SOURCES[key][1]:
            raise ValueError(f"source digest does not match pinned 2023 PUF: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("all_units", type=Path)
    parser.add_argument("vacant", type=Path)
    args = parser.parse_args()
    report = analyze(join(read_source(args.all_units, "all_units"), read_source(args.vacant, "vacant")))
    print(json.dumps(report, indent=2, sort_keys=True, allow_nan=False))


if __name__ == "__main__":
    main()
