"""Replay calendar time and disposition jointly from DOJ FY2025 releases."""
import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import xml.etree.ElementTree as ET

CSV_SHA = "32a02e01e57416e1f2f189f722685bbf83ac0c8e4ebe657f9160293b5a274e95"
XML_SHA = "21f6de90200889dd74d412ffed33f0c683cf3e0ad19fd6b30387922499e1ca7f"
FY_START, FY_STOP = date(2024, 10, 1), date(2025, 10, 1)
COMPONENT_ALIAS = {"ANTITRUST": "Antitrust", "Civil Rights Division": "Civil Rights", "TAX": "Tax"}
CONSULTATION = "Is This A Consultation? (Y/N)"
REQUIRED = {"Component/Office", "Request Number", CONSULTATION, "Date Completed",
            "Date Initially Received", "Track", "Disposition Reason"}
WINDOWS = (14, 30, 60, 90)
TRACKS = ("S", "C", "E", "unrecorded")
DISPOSITIONS = {str(i) for i in range(1, 13)}


def _date(field):
    return datetime.strptime(field, "%m/%d/%Y").date()


def joint_bounds(total, fast, grant):
    if min(total, fast, grant) < 0 or max(fast, grant) > total:
        raise ValueError("invalid 2-by-2 margins")
    return max(0, fast + grant - total), min(fast, grant)


def _frame(cells):
    both, fast_only, grant_only, neither = (cells[k] for k in
                                             ((True, True), (True, False), (False, True), (False, False)))
    n = sum(cells.values())
    fast, grant = both + fast_only, both + grant_only
    return {
        "total": n, "fast": fast, "any_grant": grant,
        "fast_and_grant": both, "fast_without_grant": fast_only,
        "slow_with_grant": grant_only, "slow_without_grant": neither,
        "joint_count_bounds_given_margins": joint_bounds(n, fast, grant),
        "independence_joint_count": str(Fraction(fast * grant, n)) if n else None,
    }


def from_csv(stream):
    reader = csv.DictReader(stream)
    if not reader.fieldnames or not REQUIRED <= set(reader.fieldnames):
        raise ValueError("unexpected CSV schema")
    counters = Counter()
    seen = set()
    status = Counter()
    comps = defaultdict(Counter)
    grids = {d: {t: Counter() for t in TRACKS} for d in WINDOWS}
    for row in reader:
        counters["rows"] += 1
        if None in row or any(v is None for v in row.values()):
            raise ValueError("invalid CSV row length")
        consultation = row[CONSULTATION].strip()
        if consultation not in {"N", "Y"}:
            raise ValueError("unrecognized consultation flag")
        if consultation == "Y":
            counters["consultation_rows"] += 1
            continue
        close = row["Date Completed"].strip()
        if not close:
            counters["nonconsultation_without_completion"] += 1
            continue
        finished = _date(close)
        if not FY_START <= finished < FY_STOP:
            counters["nonconsultation_completed_outside_fy"] += 1
            continue
        start = _date(row["Date Initially Received"].strip())
        elapsed = (finished - start).days
        disp = row["Disposition Reason"].strip()
        track = row["Track"].strip() or "unrecorded"
        component = row["Component/Office"].strip()
        component = COMPONENT_ALIAS.get(component, component)
        key = (component, row["Request Number"].strip())
        if elapsed < 0 or disp not in DISPOSITIONS or track not in TRACKS:
            raise ValueError("invalid elapsed time, track or disposition")
        if not all(key) or key in seen:
            raise ValueError("empty or repeated component/request key")
        seen.add(key)
        status[disp] += 1
        comps[component][disp] += 1
        for window, buckets in grids.items():
            buckets[track][elapsed <= window, disp in {"1", "2"}] += 1
    return counters, status, comps, grids


def from_xml(data):
    root = ET.fromstring(data)
    for node in root.iter():
        node.tag = node.tag.rsplit("}", 1)[-1]
        node.attrib = {key.rsplit("}", 1)[-1]: v for key, v in node.attrib.items()}
    org = {n.attrib["id"]: n.findtext("OrganizationAbbreviationText")
           for n in root.iter() if n.tag in {"Organization", "OrganizationSubUnit"} and "id" in n.attrib}
    dispositions = root.find("RequestDispositionSection")
    if dispositions is None:
        raise ValueError("missing disposition section")
    vals = {e.attrib["id"]: tuple(int(e.findtext("RequestDisposition" + tag + "Quantity"))
                                 for tag in ("Total", "FullGrant", "PartialGrant"))
            for e in dispositions.findall("RequestDisposition")}
    norms = {}
    for e in dispositions.findall("RequestDispositionOrganizationAssociation"):
        name = org[e.find("OrganizationReference").attrib["ref"]]
        if name in norms:
            raise ValueError("duplicate organization in XML")
        norms[name] = vals[e.find("ComponentDataReference").attrib["ref"]]
    return norms


def _checked(path, digest):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError("SHA-256 does not match pinned source")
    return data


def replay(raw, xml):
    counters, status, comp, grids = from_csv(StringIO(_checked(raw, CSV_SHA).decode("cp1252"), newline=""))
    table = from_xml(_checked(xml, XML_SHA))
    overall = table.pop("DOJ")
    if set(comp) != set(table):
        raise ValueError("component frames do not match")
    def totals(c):
        return sum(c.values()), c["1"], c["2"]

    discrepancies = {name: {"raw": totals(comp[name]), "published": table[name]}
                     for name in sorted(table) if totals(comp[name]) != table[name]}
    raw_total = totals(status)
    frame_by_track = {t: _frame(c) for t, c in grids[30].items()}
    return {
        "raw_sha256": CSV_SHA, "xml_sha256": XML_SHA, "filter_counts": dict(counters),
        "raw_disposition_counts": dict(status), "component_count": len(comp),
        "component_total_full_partial_discrepancies": discrepancies,
        "total_full_partial": {
            "raw": raw_total, "published_agency_row": overall,
            "published_component_sum": tuple(map(sum, zip(*table.values()))),
            "published_agency_minus_raw": tuple(x - y for x, y in zip(overall, raw_total)),
        },
        "calendar_day_cutoffs": {d: _frame(sum(groups.values(), Counter())) for d, groups in grids.items()},
        "day30_by_track": frame_by_track,
        "day30_track_margin_joint_bounds": tuple(map(sum, zip(*(
            f["joint_count_bounds_given_margins"] for f in frame_by_track.values())))),
        "day30_independence_given_track_joint_count": str(sum(Fraction(
            f["independence_joint_count"] or 0) for f in frame_by_track.values())),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raw_csv")
    parser.add_argument("annual_xml")
    args = parser.parse_args()
    print(json.dumps(replay(args.raw_csv, args.annual_xml), sort_keys=True, indent=2))
