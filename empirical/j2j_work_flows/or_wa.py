"""Validate 2024 Oregon/Washington job switches using the pinned Census J2JOD release."""

import argparse
from collections import Counter
import csv
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path


BASE_URL = "https://lehd.ces.census.gov/data/j2j/R2026Q3"
CODES = {"or": "41", "wa": "53"}
PINS = {
    "or": "18fd7946e608d35bdcf61cdeb9ac34e04709479d3b3eef81432350cc27bd192d",
    "wa": "0c11e640f93d336819e9e26458802a12eb689c7bebbcd6364a0d7159fffa760e",
}
KEYS = ("EE", "AQHire", "EES", "AQHireS")
TOTALS = dict(periodicity="Q", seasonadj="U", geo_level="S", ind_level="A",
              industry="00", ownercode="A00", sex="0", agegrp="A00", race="A0",
              ethnicity="A0", education="E0", firmage="0", firmsize="0",
              ind_level_orig="A", industry_orig="00", ownercode_orig="A00",
              firmage_orig="0", firmsize_orig="0")
REQUIRED = set(TOTALS) | set(KEYS) | {"s"+k for k in KEYS} | {
    "year", "quarter", "geography", "geography_orig", "geo_level_orig", "agg_level",
}


def filename(state):
    return f"j2jod_{state}_d_f_gs_n_oslp_u.csv.gz"


def expected_rows(state):
    x, y = ("41", "53") if state == "or" else ("53", "41")
    return {(q, origin, dest) for q in range(1, 5)
            for origin, dest in (("00", x), (x, x), (x, y), (y, x))}


def extract(path, state, pin):
    if state not in CODES:
        raise ValueError("Unknown J2JOD reference state")
    with path.open("rb") as raw:
        digest = sha256()
        for block in iter(lambda: raw.read(65536), b""):
            digest.update(block)
        if digest.hexdigest() != pin:
            raise ValueError(f"Unexpected compressed SHA-256: {path}")
        raw.seek(0)
        with gzip.open(raw, "rt", encoding="ascii", newline="") as f:
            reader = csv.DictReader(f, strict=True)
            if (reader.fieldnames is None or not REQUIRED <= set(reader.fieldnames)
                    or len(set(reader.fieldnames)) != len(reader.fieldnames)):
                raise ValueError("Unexpected J2JOD schema")
            found = {}
            wanted = expected_rows(state)
            for row in reader:
                if row["year"] != "2024" or row["quarter"] not in ("1", "2", "3", "4"):
                    continue
                o, d = row["geography_orig"], row["geography"]
                key = int(row["quarter"]), o, d
                if key not in wanted:
                    continue
                if (None in row or not all(row[k] == v for k, v in TOTALS.items())
                        or (row["geo_level_orig"], row["agg_level"]) !=
                        (("N", "1025") if o == "00" else ("S", "197633"))):
                    raise ValueError(f"Unexpected selected cell dimensions: {key}")
                if key in found:
                    raise ValueError(f"Duplicate selected cell: {key}")
                counts = {}
                for k in KEYS:
                    val = row[k]
                    if (row["s"+k] != "1" or val is None or not val.isascii()
                            or not val.isdecimal()):
                        raise ValueError(f"Unavailable/malformed J2JOD estimate: {key} {k}")
                    counts[k] = int(val)
                if counts["EES"] > counts["EE"] or counts["AQHireS"] > counts["AQHire"]:
                    raise ValueError(f"Stable count exceeds full count: {key}")
                found[key] = counts
            if found.keys() != wanted:
                raise ValueError(f"Missing selected cells: {sorted(wanted - found.keys())}")
            return found


def summarize(returns):
    # Bilateral directions are published in both files. Agreement is checked,
    # then each distinct cell is counted once. The national row is a separate
    # denominator, never added to its constituent state-to-state estimates.
    canonical = {}
    for state, records in returns.items():
        if records.keys() != expected_rows(state):
            raise ValueError(f"Wrong scope for {state}")
        for key, row in records.items():
            if key in canonical and canonical[key] != row:
                raise ValueError(f"Reference files disagree for {key}")
            canonical[key] = row
    if returns.keys() != CODES.keys():
        raise ValueError("Both reference files are required")

    def count(o, d):
        out = Counter()
        for q in range(1, 5):
            out.update(canonical[q, o, d])
        return dict(out, switches=out["EE"]+out["AQHire"],
                    stable_switches=out["EES"]+out["AQHireS"])

    def share(n, d):
        return str(Fraction(n, d)) if d else None

    outcomes = {}
    for state, d in CODES.items():
        o = "53" if d == "41" else "41"
        pair, same, total = count(o, d), count(d, d), count("00", d)
        for q in range(1, 5):
            if any(canonical[q, o, d][k]+canonical[q, d, d][k] > canonical[q, "00", d][k]
                   for k in KEYS):
                raise ValueError(f"Published components exceed denominator: {d} quarter {q}")
        outcomes[state] = dict(
            partner_origin=pair, same_state_origin=same, all_origin_to_destination=total,
            partner_share_of_all_origin_switches=share(pair["switches"], total["switches"]),
            partner_stable_share_of_partner_switches=share(pair["stable_switches"], pair["switches"]),
        )
    return outcomes, [{"quarter": q, "origin_fips": o, "destination_fips": d, **row}
                      for (q, o, d), row in sorted(canonical.items())]


def evaluate(directory):
    state_rows = {s: extract(directory / filename(s), s, pin) for s, pin in PINS.items()}
    outcomes, rows = summarize(state_rows)
    to_wa = outcomes["wa"]["partner_origin"]["switches"]
    to_or = outcomes["or"]["partner_origin"]["switches"]
    return dict(
        schema="institutional-lab/j2j-oregon-washington/v1", release="R2026Q3", year=2024,
        sources={s: dict(url=f"{BASE_URL}/{s}/j2jod/{filename(s)}", gzip_sha256=pin,
                         metadata_url=f"{BASE_URL}/{s}/j2jod/version_j2jod.txt")
                 for s, pin in PINS.items()},
        coverage="Main-job-to-main-job hires, unadjusted, state/local/private UI coverage",
        by_destination=outcomes, quarters=rows, bilateral_switches=to_wa+to_or,
        excess_or_to_wa=to_wa-to_or,
        limits="Events, not distinct annual persons, residential moves, or employment hazards.",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path, help="Directory with the two original Census files")
    print(json.dumps(evaluate(p.parse_args().directory), sort_keys=True, indent=2))
