"""Validate the 2024 ACS bilateral endpoint benchmark without imputing N cells."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from hashlib import sha256
import io
import json
from pathlib import Path

from validation.acs_route_identification.assay import SOURCE, SOURCE_SHA256, STATES, witness

ROOT = Path(__file__).resolve().parent
WORKBOOK_SHA256 = "9fcbca6df66289bd13fa7b95ac07aaeaeb7adac448458ff09273f37f014c4c85"
WORKBOOK_URL = (
    "https://www2.census.gov/programs-surveys/demo/tables/geographic-mobility/"
    "2024/state-to-state-migration/State_to_State_Migration_Table_2024_T13.xlsx"
)
NORMALIZED_SHA256 = "43e29f70e12a5fad4b3cf2267e96dadfac512842322fdcd718dc6b1eb55d6e08"
FIELDS = ("origin", "destination", "status", "estimate", "moe_90")
CODES = tuple(s[-2:] for s in STATES)
NAMES = (
    "Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|"
    "District of Columbia|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|"
    "Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|"
    "Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|"
    "North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|"
    "South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|"
    "West Virginia|Wisconsin|Wyoming"
).split("|")
NAME_TO_CODE = dict(zip(NAMES, CODES, strict=True))


def workbook_rows(path, margins):
    """Reproduce normalized data from the exact official XLSX (optional openpyxl)."""
    import openpyxl

    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != WORKBOOK_SHA256:
        raise ValueError("workbook hash differs from pinned Census source")
    book = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    try:
        primary, tool = book["Table"], book["tool_input"]
        if tuple(cell.value for cell in primary[5][:2]) != (
            "Current residence", "Residence 1 year ago2"
        ) or tuple(cell.value for cell in tool[1][:4]) != (
            "Residence 1 Year Ago", "Current Residence", "Estimate", "MOE"
        ):
            raise ValueError("unexpected workbook orientation headers")

        def code(value):
            return NAME_TO_CODE.get(value.strip()) if isinstance(value, str) else None

        def matrix(sheet, start, current_first):
            result = {}
            for a, b, estimate, moe in sheet.iter_rows(min_row=start, max_col=4, values_only=True):
                i, j = (code(b), code(a)) if current_first else (code(a), code(b))
                if i is None or j is None:
                    continue  # both endpoints must be in the 50-state/DC frame
                if (i, j) in result:
                    raise ValueError("duplicate workbook route")
                result[i, j] = estimate, moe
            return result

        routes = matrix(primary, 9, True)
        if routes != matrix(tool, 2, False) or len(routes) != len(CODES) ** 2:
            raise ValueError("primary and look-up source grids do not match 51 x 51")
        for sheet, direction in (("Supplemental - Current Res", "inbound"),
                                 ("Supplemental - Res 1 Year Ago", "outbound")):
            seen = {}
            for row in book[sheet].iter_rows(min_row=9, max_col=9, values_only=True):
                key = code(row[0])
                if key is None:
                    continue
                if key in seen or any(type(x) is not int for x in row[7:9]):
                    raise ValueError("invalid supplemental workbook margin")
                seen[key] = tuple(row[7:9])
            if seen != {i: (m[direction], m[f"{direction}_source_moe_90"])
                        for i, m in margins.items()}:
                raise ValueError("supplemental workbook margins differ from ACS paired totals")

        rows = []
        for (i, j), (estimate, moe) in sorted(routes.items()):
            if i == j and (estimate, moe) == ("X", "X"):
                rows.append((i, j, "not_applicable", "", ""))
            elif i != j and (estimate, moe) == ("N", "N"):
                rows.append((i, j, "suppressed", "", ""))
            elif i != j and all(type(x) is int and x >= 0 for x in (estimate, moe)):
                rows.append((i, j, "published", str(estimate), str(moe)))
            else:
                raise ValueError("invalid workbook count/MOE or structural mask")
        return rows
    finally:
        book.close()


def normalized_bytes(rows):
    result = io.StringIO(newline="")
    writer = csv.writer(result, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(rows)
    return result.getvalue().encode("ascii")


def published_margins():
    data = SOURCE.read_bytes()
    if sha256(data).hexdigest() != SOURCE_SHA256:
        raise ValueError("paired margins hash differs from pinned source")
    y = json.loads(data)["years"]["2024"]
    if sorted(y["state_totals"]) != list(STATES):
        raise ValueError("paired margins have the wrong state universe")
    return {s[-2:]: row for s, row in y["state_totals"].items()}, (
        y["national_interstate_movers_by_age"]["1 year and over"]
    )


def read_grid(data):
    reader = csv.reader(io.StringIO(data.decode("ascii"), newline=""))
    if tuple(next(reader, ())) != FIELDS:
        raise ValueError("wrong normalized columns")
    routes = {}
    for origin, dest, status, estimate, moe in reader:
        pair = origin, dest
        if origin not in CODES or dest not in CODES or pair in routes:
            raise ValueError("invalid or duplicate normalized route")
        if origin == dest:
            if (status, estimate, moe) != ("not_applicable", "", ""):
                raise ValueError("structural diagonal must be not applicable")
            routes[pair] = None
        elif (status, estimate, moe) == ("suppressed", "", ""):
            routes[pair] = None
        elif status == "published" and all(
            s.isdecimal() and str(int(s)) == s for s in (estimate, moe)
        ):
            routes[pair] = (int(estimate), int(moe))
        else:
            raise ValueError("invalid off-diagonal estimate/MOE or mask")
    if len(routes) != len(CODES) ** 2:
        raise ValueError("incomplete normalized grid")
    return routes


def load_normalized(path):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != NORMALIZED_SHA256:
        raise ValueError("normalized route grid hash differs from pinned export")
    return data


def summarize(data, margins, total):
    routes = read_grid(data)
    fixed = {p: cell[0] for p, cell in routes.items() if cell is not None}
    supply, demand = ({i: row[key] for i, row in margins.items()}
                      for key in ("outbound", "inbound"))
    if sum(supply.values()) != total or sum(demand.values()) != total:
        raise ValueError("national margins fail to reconcile")
    pub_out, pub_in = Counter(), Counter()
    for (i, j), n in fixed.items():
        pub_out[i] += n
        pub_in[j] += n
    residual_out = {i: supply[i] - pub_out[i] for i in CODES}
    residual_in = {j: demand[j] - pub_in[j] for j in CODES}
    # Feasibility check only. Do not expose a fabricated route completion as data.
    witness(supply, demand, fixed)
    return {
        "schema": "institutional-lab/acs-bilateral-2024/v1",
        "year": 2024,
        "scope": "ACS 1-year respondents aged one and over, both endpoints in states/DC",
        "workbook_url": WORKBOOK_URL,
        "workbook_sha256": WORKBOOK_SHA256,
        "normalized_sha256": sha256(data).hexdigest(),
        "paired_sha256": SOURCE_SHA256,
        "national_interstate": total,
        "route_counts": {
            "structural_diagonal": len(CODES),
            "published_positive": sum(n > 0 for n in fixed.values()),
            "published_zero": sum(n == 0 for n in fixed.values()),
            "suppressed": len(routes) - len(CODES) - len(fixed),
        },
        "published_mass": sum(fixed.values()),
        "suppressed_aggregate_residual": total - sum(fixed.values()),
        "suppressed_residual_by_origin": residual_out,
        "suppressed_residual_by_destination": residual_in,
        "fixed_margin_completion_exists": True,
        "oregon_to_washington": dict(zip(("estimate", "moe_90"), routes["41", "53"])),
        "washington_to_oregon": dict(zip(("estimate", "moe_90"), routes["53", "41"])),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workbook", type=Path, help="verify and replay the pinned XLSX")
    args = parser.parse_args(argv)
    margins, total = published_margins()
    data = load_normalized(ROOT / "routes.csv")
    if args.workbook is not None and normalized_bytes(workbook_rows(args.workbook, margins)) != data:
        parser.error("raw workbook replay differs from committed normalized data")
    print(json.dumps(summarize(data, margins, total), sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
