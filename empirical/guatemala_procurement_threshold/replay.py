"""Aggregate Romero's public bid archive without keeping firm identifiers."""

import argparse
from collections import Counter
import csv
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path


SOURCE = "https://dataverse.harvard.edu/api/access/datafile/10209638"
SOURCE_SHA256 = "21b515c155d8ac0e6d0ba60bee8cfa13b077196c567e6cd39625df1117370543"
CENTERS = (80000, 90000, 100000)
WIDTHS = (2000, 5000, 10000)
THRESHOLD = 90000
YEARS = tuple(range(2013, 2020))
SIDES = ("below", "exact", "above")
MODES = {"1": "direct_purchase", "2": "cotizacion", "3": "licitacion", "999": "other"}
GROUPS = ("not_connected", "connected")


def side(value, center, width):
    """Keep the legal threshold itself distinct from both strict sides."""
    distance = value - center
    if abs(distance) > width:
        return None
    return "below" if distance < 0 else "above" if distance > 0 else "exact"


def capacity_group(year, score):
    if not score:
        return "missing"
    cap = Decimal(".2081" if year < 2016 else ".3901")
    return "high" if Decimal(score) > cap else "low"


def summarize(rows):
    bids = Counter()
    awards = Counter()
    sole = Counter()
    award_count = Counter()
    near_mode = Counter()
    near_year = Counter()
    near_group = Counter()
    excluded = Counter()
    for row in rows:
        year = int(row["year"])
        flag = row["connectedbin"]
        if year not in YEARS or flag not in ("0", "1"):
            raise ValueError("Unexpected year or connection code")
        conn = GROUPS[int(flag)]
        bids[year, conn] += 1
        if row["award"] != "1":
            if row["award"] != "0":
                raise ValueError("Unexpected award code")
            continue
        awards[year, conn] += 1
        risk = int(row["risky_award"])
        if risk not in (0, 1):
            raise ValueError("Unexpected sole bidder code")
        sole[year, conn] += risk
        award_count[int(row["n_winners"])] += 1
        if not row["contract_value"]:
            excluded["missing_value"] += 1
            continue
        value = Decimal(row["contract_value"])
        mode = MODES[row["modality_cat"]]
        cap = capacity_group(year, row["b_capacity"])
        if cap == "missing":
            excluded["missing_capacity_from_group_panel"] += 1

        for center in CENTERS:
            s = side(value, center, WIDTHS[0])
            if s is not None:
                near_mode[center, mode, s] += 1
                if center == THRESHOLD:
                    near_year[year, s] += 1

        if cap != "missing":
            for width in WIDTHS:
                s = side(value, THRESHOLD, width)
                if s is not None:
                    near_group[width, cap, conn, s] += 1

    def slices(counter, *key):
        return [counter[key + (s,)] for s in SIDES]

    return {
        "bid_rows": sum(bids.values()),
        "winning_bid_rows": sum(awards.values()),
        "winning_rows_by_reported_winner_count": dict(sorted(award_count.items())),
        "missing_counters": dict(excluded),
        "connections_by_year": {
            year: {
                conn: [bids[year, conn], awards[year, conn], sole[year, conn]]
                for conn in GROUPS
            } for year in YEARS
        },
        "count_fields_connections": ["bid_rows", "winning_bid_rows", "sole_bidder_winning_rows"],
        "side_fields": SIDES,
        "nearby_centers_width_2000_by_mode": {
            center: {m: slices(near_mode, center, m) for m in MODES.values()}
            for center in CENTERS
        },
        "threshold_90000_width_2000_by_year": {year: slices(near_year, year) for year in YEARS},
        "threshold_90000_by_capacity_connection": {
            width: {cap: {conn: slices(near_group, width, cap, conn) for conn in GROUPS}
                    for cap in ("low", "high")} for width in WIDTHS
        },
        "threshold_90000_width_2000_diagnostics": {
            "direct_purchase_fraction_of_below": str(Fraction(
                near_mode[THRESHOLD, "direct_purchase", "below"],
                sum(near_mode[THRESHOLD, m, "below"] for m in MODES.values()))),
            "post_2015_fraction_of_below": str(Fraction(
                sum(near_year[year, "below"] for year in YEARS if year >= 2016),
                sum(near_year[year, "below"] for year in YEARS))),
        },
    }


def report(path):
    with path.open("rb") as raw:
        digest = sha256()
        for chunk in iter(lambda: raw.read(1 << 20), b""):
            digest.update(chunk)
    if digest.hexdigest() != SOURCE_SHA256:
        raise ValueError(f"Unexpected Dataverse export SHA-256: {digest.hexdigest()}")
    with path.open(encoding="utf-8", newline="") as handle:
        result = summarize(csv.DictReader(handle, delimiter="\t"))
    return {
        "source": {"url": SOURCE, "sha256": SOURCE_SHA256, "doi": "10.7910/DVN/LJLWKN",
                   "paper_doi": "10.1177/00104140241259448"},
        **result,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("export", type=Path, help="Pinned Dataverse TAB export")
    print(json.dumps(report(parser.parse_args().export), indent=2, sort_keys=True))
