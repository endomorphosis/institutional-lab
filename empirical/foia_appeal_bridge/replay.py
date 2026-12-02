"""Reconcile appeal stock-flow and exact-key follow-up without publishing IDs."""
import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from datetime import date, datetime
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import xml.etree.ElementTree as ET

SOURCES = {
    2024: ("a5edad99b862649e336e80c05320fd3128edf481005298d91bd793fb8b8d953c",
           "1bec0365eb0f3b0bee6b22b0accf6be6928f59b4356f7ce4111eab05eb55a5a4"),
    2025: ("32a02e01e57416e1f2f189f722685bbf83ac0c8e4ebe657f9160293b5a274e95",
           "21f6de90200889dd74d412ffed33f0c683cf3e0ad19fd6b30387922499e1ca7f"),
}
LABELS = {
    "Affirmed on Appeal": "affirmed",
    "Partially Affirmed & Partially Reversed/Remanded": "partial_reversal_or_remand",
    "Completely Reversed/Remanded": "full_reversal_or_remand",
    "Closed for Other Reasons": "other_closure",
}
RECEIVED, CLOSED, DISPOSITION = ("Appeal Date Received", "Appeal Date Closed", "Appeal Disposition")
REQUIRED = {RECEIVED, CLOSED, DISPOSITION, "Component/Office", "Request Number",
            "Date Initially Received", "Date Completed", "Is This A Consultation? (Y/N)"}
OUTCOMES = (*LABELS.values(), "pending", "closed_without_disposition")


@dataclass(frozen=True)
class Appeal:
    received: date
    closed: date | None
    outcome: str


def _date(value):
    return datetime.strptime(value, "%m/%d/%Y").date()


def read_appeals(stream, fy):
    if fy == 2024:
        # Title line and grouping header precede the actual field names.
        next(stream)
        next(stream)
    reader = csv.DictReader(stream)
    if not reader.fieldnames or not REQUIRED <= set(reader.fieldnames):
        raise ValueError("unexpected appeal CSV header")
    start, end = date(fy-1, 10, 1), date(fy, 10, 1)
    appeals = {}
    rows = 0
    for row in reader:
        rows += 1
        if None in row or any(v is None for v in row.values()):
            raise ValueError("invalid CSV row length")
        got, closed, tag = (row[k].strip() for k in (RECEIVED, CLOSED, DISPOSITION))
        if not (got or closed or tag):
            continue
        office, key = (row[k].strip() for k in ("Component/Office", "Request Number"))
        if not got or not key or office != "OIP" or row["Is This A Consultation? (Y/N)"].strip() != "N":
            raise ValueError("unexpected appeal key or received field")
        if row["Date Initially Received"].strip() or row["Date Completed"].strip():
            raise ValueError("unexpected linkage to initial request row")
        received = _date(got)
        done = _date(closed) if closed else None
        if received >= end or (done and (not start <= done < end or done < received)):
            raise ValueError("invalid appeal date ordering")
        if (tag and (not done or tag not in LABELS)) or (office, key) in appeals:
            raise ValueError("invalid appeal outcome or repeated key")
        outcome = LABELS[tag] if tag else ("closed_without_disposition" if done else "pending")
        appeals[(office, key)] = Appeal(received, done, outcome)
    return rows, appeals


def _xml_summary(data):
    root = ET.fromstring(data)
    for item in root.iter():
        item.tag = item.tag.rsplit("}", 1)[-1]
        item.attrib = {k.rsplit("}", 1)[-1]: v for k, v in item.attrib.items()}

    def agency(section, prefix, suffixes):
        table = root.find(section)
        links = [a.find("ComponentDataReference").attrib["ref"] for a in table
                 if a.tag.endswith("OrganizationAssociation")
                 and a.find("OrganizationReference").attrib["ref"] == "ORG0"]
        if len(links) != 1:
            raise ValueError("agency XML association missing or ambiguous")
        [line] = [e for e in table.findall(prefix) if e.attrib.get("id") == links[0]]
        return [int(line.findtext(prefix + k + "Quantity")) for k in suffixes]

    stock = agency("ProcessedAppealSection", "ProcessingStatistics",
                   ("PendingAtStart", "Received", "Processed", "PendingAtEnd"))
    outcomes = agency("AppealDispositionSection", "AppealDisposition",
                      ("Affirmed", "Partial", "Reversed", "Other", "Total"))
    if stock[0] + stock[1] != stock[2] + stock[3] or sum(outcomes[:4]) != outcomes[4]:
        raise ValueError("published appeal totals do not add")
    return stock, outcomes


def _count(appeals):
    c = Counter(a.outcome for a in appeals)
    return {o: c[o] for o in OUTCOMES}


def _remand(c):
    return c["partial_reversal_or_remand"] + c["full_reversal_or_remand"]


def summarize(rows, appeals, published, fy):
    opening, incoming = {}, {}
    for key, a in appeals.items():
        (opening if a.received < date(fy-1, 10, 1) else incoming)[key] = a
    c = _count(appeals.values())
    counts = c["pending"], [c[k] for k in LABELS.values()]
    raw = [len(opening), len(incoming), len(appeals)-counts[0], counts[0]]
    outcomes = counts[1] + [sum(counts[1])]
    if raw != published[0] or outcomes != published[1]:
        raise ValueError("raw fiscal and published totals do not reconcile")
    return opening, incoming, {
        "source_data_rows": rows,
        "stock_open_receipts_closures_stock_close": raw,
        "dispositions": c,
        "opening_stock_outcomes": _count(opening.values()),
        "new_receipts_outcomes": _count(incoming.values()),
    }


def compare(prior, latest_opening, latest_incoming):
    pending = {k: a for k, a in prior.items() if a.closed is None}
    if prior.keys() & latest_incoming.keys() or (prior.keys() - pending.keys()) & latest_opening.keys():
        raise ValueError("appeal reappears outside the applicable carry-in frame")
    matched = {k for k in pending.keys() & latest_opening.keys()
               if pending[k].received == latest_opening[k].received}
    if len(matched) != len(pending.keys() & latest_opening.keys()):
        raise ValueError("shared appeal key has changed receipt date")
    matches = _count(latest_opening[k] for k in matched)
    latest_only = _count(a for k, a in latest_opening.items() if k not in matched)
    complete = sum(matches.values()) - matches["pending"] - matches["closed_without_disposition"]
    known = _remand(matches)
    return {
        "prior_pending_count": len(pending),
        "matched": len(matched),
        "matched_outcomes": matches,
        "prior_pending_not_linked": len(pending)-len(matched),
        "latest_opening_not_linked": len(latest_opening)-len(matched),
        "latest_opening_unlinked_outcomes": latest_only,
        "prior_pending_reversal_or_remand_count_bounds": [known, known + len(pending)-complete],
    }


def _pin(path, expected):
    data = Path(path).read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError("source SHA-256 mismatch")
    return data


def replay(source):
    results, records = {}, {}
    for fy, (csv_sha, xml_sha) in SOURCES.items():
        suffix = str(fy)[-2:]
        raw = _pin(source / (suffix + ".csv"), csv_sha)
        published = _xml_summary(_pin(source / (suffix + ".xml"), xml_sha))
        rows, appeals = read_appeals(StringIO(raw.decode("utf-8-sig" if fy == 2024 else "cp1252"),
                                               newline=""), fy)
        opening, incoming, result = summarize(rows, appeals, published, fy)
        records[fy] = appeals, opening, incoming
        results[str(fy)] = result
    prior = records[2024][0]
    _, next_opening, next_incoming = records[2025]
    return {"source_csv_xml_sha256": SOURCES, "years": results,
            "fiscal_boundary_linkage": compare(prior, next_opening, next_incoming)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(args.source), sort_keys=True, indent=2))
