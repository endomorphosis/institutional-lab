"""Reproduce a bounded 2024 LODES workplace-link calibration target."""

import argparse
import csv
from fractions import Fraction
import gzip
from hashlib import sha256
import json
from pathlib import Path


BASE_URL = "https://lehd.ces.census.gov/data/lodes/LODES8"
# Census SHA-256 sidecars checksum the decompressed CSV, not the gzip envelope.
PINS = {
    ("or", "main"): "e77ecd18449bacf5f09e5f1a586a45937369dd83bb3b6f0fe25b40bde5333748",
    ("or", "aux"): "7510b75fdb2426a34207b0fdf3cf6c37b9b2d65190ae7c0883960dc9770624c5",
    ("wa", "main"): "16605084c25449f6d895c5ba08c6aaa5411c89b9084da5cc00248eee4f4b6afb",
    ("wa", "aux"): "b28baaf39e51893de7d68e6a9b19ec128d786c3c92d7de3a0db82c7834375a91",
}
STATE = {"or": "41", "wa": "53"}
COUNTIES = {"or": {"41005", "41051", "41067"}, "wa": {"53011"}}
COLUMNS = ("w_geocode,h_geocode,S000,SA01,SA02,SA03,SE01,SE02,SE03,"
           "SI01,SI02,SI03,createdate").split(",")


def filename(state, part):
    return f"{state}_od_{part}_JT01_2024.csv"


def digits(value, size=None):
    return bool(value) and value.isascii() and value.isdecimal() and (
        size is None or len(value) == size)


def aggregate(path, state, part, expected_sha):
    """Verify the CSV source while accumulating S000 once per row."""
    if state not in STATE or part not in {"main", "aux"}:
        raise ValueError("Unknown workplace state or OD file part")
    other = "wa" if state == "or" else "or"
    digest = sha256()
    rows = total = partner = local_pair = local_work = 0
    with gzip.open(path, "rb") as raw:
        def lines():
            for line in raw:
                digest.update(line)
                yield line.decode("ascii")

        reader = csv.reader(lines(), strict=True)
        if next(reader, None) != COLUMNS:
            raise ValueError("Unexpected LODES OD schema")
        for line, row in enumerate(reader, 2):
            if (len(row) != len(COLUMNS) or not digits(row[0], 15)
                    or not digits(row[1], 15) or not digits(row[2])
                    or not digits(row[-1], 8)):
                raise ValueError(f"Malformed OD row at line {line}")
            work, home = row[:2]
            jobs = int(row[2])
            if (work[:2] != STATE[state]
                    or (home[:2] == STATE[state]) != (part == "main") or jobs <= 0):
                raise ValueError(f"Wrong OD geography or count at line {line}")
            rows += 1
            total += jobs
            work_local = work[:5] in COUNTIES[state]
            if work_local:
                local_work += jobs
            if home[:2] == STATE[other]:
                partner += jobs
                if work_local and home[:5] in COUNTIES[other]:
                    local_pair += jobs
    if not rows or digest.hexdigest() != expected_sha:
        raise ValueError(f"Empty or unverified OD source: {path}")
    return dict(csv_rows=rows, jobs=total, partner_home_jobs=partner,
                corridor_pair_jobs=local_pair, corridor_workplace_jobs=local_work)


def summarize(main, aux):
    within, external = main["jobs"], aux["jobs"]
    partner, pair = aux["partner_home_jobs"], aux["corridor_pair_jobs"]
    work, local_work = within+external, main["corridor_workplace_jobs"]+aux["corridor_workplace_jobs"]

    def share(n, d):
        return str(Fraction(n, d)) if d else None

    return dict(
        workplace_jobs=work, in_state_home_jobs=within, partner_home_jobs=partner,
        other_out_of_state_home_jobs=external-partner,
        corridor_pair_jobs=pair, corridor_workplace_jobs=local_work,
        out_of_state_home_share_of_workplace_jobs=share(external, work),
        partner_home_share_of_workplace_jobs=share(partner, work),
        partner_home_share_of_out_of_state_home_jobs=share(partner, external),
        corridor_pair_share_of_bilateral_direction=share(pair, partner),
        opposite_corridor_home_share_of_corridor_workplace_jobs=share(pair, local_work),
    )


def evaluate(directory):
    """Aggregate only these four pinned files; no outbound rate is inferred."""
    components, by_work = {}, {}
    for state in STATE:
        for part in ("main", "aux"):
            name = filename(state, part)
            pin = PINS[state, part]
            data = aggregate(directory / (name+".gz"), state, part, pin)
            components[state, part] = {
                "source_url": f"{BASE_URL}/{state}/od/{name}.gz",
                "census_checksum_url": f"{BASE_URL}/{state}/od/{name}.sha256sum",
                "decompressed_sha256": pin, **data,
            }
        by_work[state] = summarize(components[state, "main"], components[state, "aux"])
    return dict(
        schema="institutional-lab/lodes-or-wa-primary-job-links/v1", year=2024,
        evidence_class="partially_synthetic_census_point_in_time_workplace_home_links",
        job_type="JT01", grouped_by="workplace_state",
        corridor_county_fips={k: sorted(v) for k,v in COUNTIES.items()},
        source_components={f"{k[0]}_{k[1]}": v for k,v in components.items()},
        by_workplace_state=by_work,
        bilateral_primary_jobs=sum(r["partner_home_jobs"] for r in by_work.values()),
        or_work_wa_home_minus_wa_work_or_home=(
            by_work["or"]["partner_home_jobs"]-by_work["wa"]["partner_home_jobs"]),
        scope="Covered primary job links; no residential transitions, physical commutes, "
              "unobserved workplace states, or occupation-specific permissions.",
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path, help="Directory holding four Census .csv.gz files")
    args = p.parse_args()
    print(json.dumps(evaluate(args.directory), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
