"""Replay the pinned BTS first release without changing its flight records."""
import argparse
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from io import TextIOWrapper
import json
from pathlib import Path
from zipfile import ZipFile

SOURCE_SHA = "201ed9b036ab9257f189b0c2c587ffc5eadc8d45a31fde61b71e0b358c873ed8"
MEMBER = "db28seg.dd.wac.202410.202509.asc"
WINDOW = {(2024, m) for m in range(10, 13)} | {(2025, m) for m in range(1, 10)}
GROUP = ("AS", "HA", "QX")


def score(counts, merge=()):
    """Exact HHI points on the original denominator; zero mass is undefined."""
    total = sum(counts.values())
    if not total:
        raise ValueError("no positive mass")
    kept = sum(n * n for carrier, n in counts.items() if carrier not in merge)
    merged = sum(counts.get(carrier, 0) for carrier in merge)
    return Fraction(10_000 * (kept + merged * merged), total * total)


def read_segments(lines):
    """Return F-only segment totals and schema/coverage counters."""
    panel = defaultdict(lambda: defaultdict(lambda: [0, 0]))
    raw = scheduled = excess = 0
    periods = set()
    entities = defaultdict(set)
    for line in lines:
        raw += 1
        row = line.rstrip("\r\n").split("|")
        if len(row) != 29 or row[-1] != "":
            raise ValueError(f"unexpected record layout at row {raw}")
        y, m = int(row[0]), int(row[1])
        if (y, m) not in WINDOW:
            raise ValueError(f"unexpected month at row {raw}")
        if row[14] != "F":
            continue
        periods.add((y, m))
        scheduled += 1
        origin, destination, carrier = (row[i].strip() for i in (2, 6, 10))
        seats, passengers = (int(row[i]) for i in (21, 22))
        if not (origin and destination and carrier) or min(seats, passengers) < 0:
            raise ValueError(f"invalid scheduled segment at row {raw}")
        if passengers > seats:
            excess += 1
        if carrier in GROUP:
            entities[carrier].add(row[11])
        target = panel[(y, m, origin, destination)][carrier]
        target[0] += passengers
        target[1] += seats
    return panel, periods, {
        "source_rows": raw, "scheduled_rows": scheduled,
        "scheduled_rows_passengers_over_seats": excess,
        "entity_codes": {k: sorted(v) for k, v in sorted(entities.items())},
    }


def _measure(cells, index):
    results = []
    for key, operators in cells:
        counts = {carrier: pair[index] for carrier, pair in operators.items()}
        if sum(counts.values()) == 0:
            continue
        split, two, three = (score(counts, g) for g in ((), GROUP[:2], GROUP))
        results.append((key, counts, split, two, three))
    if not results:
        raise ValueError("no measurable overlap")
    n = len(results)
    key, counts, split, two, three = max(results, key=lambda row: row[3] - row[2])
    increment = sorted(r[3] - r[2] for r in results)
    median = (increment[(n - 1) // 2] + increment[n // 2]) / 2
    return {
        "defined_cells": n,
        "volume": sum(sum(row[1].values()) for row in results),
        "mean_operator_hhi": float(round(sum(r[2] for r in results) / n, 6)),
        "mean_as_ha_hhi": float(round(sum(r[3] for r in results) / n, 6)),
        "mean_as_ha_qx_hhi": float(round(sum(r[4] for r in results) / n, 6)),
        "median_as_ha_delta": float(round(median, 6)),
        "positive_increment_from_qx": sum(r[4] > r[3] for r in results),
        "max_as_ha_delta": {
            "cell": list(key), "operator_counts": counts,
            "operator_hhi_exact": str(split), "as_ha_hhi_exact": str(two),
            "as_ha_qx_hhi_exact": str(three), "delta_hhi_exact": str(two - split),
        },
    }


def summarize(panel, counters):
    positive = [(k, v) for k, v in sorted(panel.items()) if sum(p[0] for p in v.values()) > 0]
    overlap = [(k, v) for k, v in positive if all(v.get(c, (0, 0))[0] > 0 for c in GROUP[:2])]
    # Preserve an order-independent receipt over every underlying carrier vector.
    canonical = [(k, sorted(v.items())) for k, v in overlap]
    digest = sha256(json.dumps(canonical, separators=(",", ":")).encode()).hexdigest()
    return {
        **counters,
        "scheduled_route_months": len(panel),
        "positive_passenger_route_months": len(positive),
        "as_ha_overlap_cells": len(overlap),
        "as_ha_overlap_directional_routes": len({k[2:] for k, _ in overlap}),
        "as_ha_overlap_by_month": {
            f"{y}-{m:02d}": sum(k[:2] == (y, m) for k, _ in overlap) for y, m in sorted(WINDOW)
        },
        "overlap_operator_vectors_sha256": digest,
        "passenger_hhi": _measure(overlap, 0),
        "seat_hhi": _measure(overlap, 1),
    }


def replay(path):
    with Path(path).open("rb") as source:
        if sha256(source.read()).hexdigest() != SOURCE_SHA:
            raise ValueError("source ZIP SHA-256 does not match pinned release")
        source.seek(0)
        with ZipFile(source) as archive, TextIOWrapper(archive.open(MEMBER), encoding="ascii") as lines:
            panel, periods, counters = read_segments(lines)
    if periods != WINDOW:
        raise ValueError("scheduled data do not cover all twelve months")
    return {"source_zip_sha256": SOURCE_SHA, **summarize(panel, counters)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip")
    args = parser.parse_args()
    print(json.dumps(replay(args.zip), indent=2, sort_keys=True))
