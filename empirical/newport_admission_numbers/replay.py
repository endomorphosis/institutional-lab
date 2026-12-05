"""Audit Newport's published Year 7 admission numbers against allocations.

This is a snapshot reconciliation, not an admissions simulator. It uses the
school-row totals as displayed, not a linked set of children.
"""
import argparse
from datetime import date
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
SCHOOLS = (
    "Bassaleg School",
    "Caerleon Comprehensive School",
    "Llanwern High School",
    "Lliswerry High School",
    "Newport High School",
    "St. Julian's School",
    "The John Frost School",
    "Ysgol Gyfun Gwent Is Coed",
)
FIELDS = (
    "preferences", "first_preferences", "published_places",
    "catchment_and_higher_priority_allocations", "noncatchment_allocations",
    "refusals", "reported_places_remaining",
)


def parse_pdf_text(extracted, snapshot_date):
    """Read exactly one row per named school and check the printed cutoff."""
    display_date = date.fromisoformat(snapshot_date).strftime("%d/%m/%Y")
    if re.findall(r"\bas at\s+([0-9/]+)", extracted) != [display_date]:
        raise ValueError(f"missing, ambiguous, or wrong cutoff ({snapshot_date})")
    rows = []
    for school in SCHOOLS:
        matches = re.findall(
            rf"^\s*{re.escape(school)}((?:[ \t]+[0-9]+){{7}})[ \t]*$",
            extracted, flags=re.MULTILINE,
        )
        if len(matches) != 1:
            raise ValueError(f"expected one seven-column row for {school}")
        rows.append(list(map(int, matches[0].split())))
    return rows


def verify_pdf(path, snapshot_date, source):
    data = path.read_bytes()
    if len(data) != source["bytes"] or hashlib.sha256(data).hexdigest() != source["sha256"]:
        raise ValueError(f"{path} is not the pinned council PDF for {snapshot_date}")
    extracted = subprocess.run(
        ["pdftotext", "-layout", "-", "-"], input=data, check=True,
        stdout=subprocess.PIPE,
    ).stdout.decode("utf-8")
    return parse_pdf_text(extracted, snapshot_date)


def capacity_parts(target, allocated):
    """Separate local remaining under a target from excess above it."""
    if any(type(n) is not int or n < 0 for n in (target, allocated)):
        raise ValueError("target and allocated must be nonnegative integers")
    return max(target - allocated, 0), max(allocated - target, 0)


def summarize(rows):
    if len(rows) != len(SCHOOLS):
        raise ValueError("expected one row per school")
    schools = {}
    for school, values in zip(SCHOOLS, rows):
        if len(values) != len(FIELDS) or any(type(n) is not int or n < 0 for n in values):
            raise ValueError(f"wrong column count or value for {school}")
        row = dict(zip(FIELDS, values))
        a = row["catchment_and_higher_priority_allocations"] + row["noncatchment_allocations"]
        remaining, excess = capacity_parts(row["published_places"], a)
        if remaining != row["reported_places_remaining"]:
            raise ValueError(f"remaining places do not reconcile for {school}")
        schools[school] = dict(row, allocations=a, excess_allocations_above_published=excess)
    summed = {
        name: sum(row[name] for row in schools.values())
        for name in next(iter(schools.values()))
    }
    pooled, pooled_excess = capacity_parts(summed["published_places"], summed["allocations"])
    return {
        "schools": schools,
        "summed_school_rows": summed,
        "pooled_net_room_if_all_places_interchangeable": pooled,
        "pooled_excess_if_all_places_interchangeable": pooled_excess,
        "minimum_total_cap_if_retaining_all_row_allocations_and_not_cutting_targets":
            summed["published_places"] + summed["excess_allocations_above_published"],
        "hard_cap_at_each_published_number_can_fit_recorded_allocations":
            summed["excess_allocations_above_published"] == 0,
    }


def report(source_dir=None):
    snapshots = {}
    for snapshot_date, source, rows in json.loads((HERE / "source_rows.json").read_text()):
        if source_dir is not None and verify_pdf(source_dir / source["filename"], snapshot_date, source) != rows:
            raise ValueError(f"source rows differ from transcription for {snapshot_date}")
        snapshots[snapshot_date] = {"source": source, **summarize(rows)}
    return {
        "scope": "Newport City Council, September 2025 secondary admissions; eight listed schools",
        "unit": "published school-row counts, not unique children, linked flows, or enrollment",
        "snapshots": snapshots,
    }


def pretty(data):
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="verify all four pinned PDFs and their extracted rows")
    args = parser.parse_args()
    print(pretty(report(args.source_dir)), end="")


if __name__ == "__main__":
    main()
