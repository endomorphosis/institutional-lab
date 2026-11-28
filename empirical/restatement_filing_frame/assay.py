"""Replay a fixed EDGAR Form 10-K/A filing frame without inferring outcomes."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
from xml.etree import ElementTree

SEC = "https://www.sec.gov/Archives/"
SCHEMA = "institutional-lab/restatement-filing-frame/v1"
DAYS = tuple(f"202602{i:02}" for i in range(2, 7))
FORM = "10-K/A"
INPUT = Path(__file__).with_name("frame.json")
SEC_PATH = re.compile(r"edgar/data/([1-9][0-9]*)/(\d{10}-\d{2}-\d{6})\.txt", re.ASCII)
DEI = re.compile(r"\{https?://xbrl\.sec\.gov/dei/\d{4}\}(\w+)", re.ASCII)
ERROR = "DocumentFinStmtErrorCorrectionFlag"
RECOVERY = "DocumentFinStmtRestatementRecoveryAnalysisFlag"
STATES = ("checked", "unchecked", "unknown")


def parse_master(raw, day):
    """Keep only exact 10-K/A records, not 10-K or similarly prefixed forms."""
    lines = raw.decode("latin1").split("\n")
    start = next(i for i, s in enumerate(lines)
                 if s.strip() == "CIK|Company Name|Form Type|Date Filed|File Name")
    rows = []
    for line in lines[start + 2:]:
        if line.strip():
            cik, tail = line.split("|", 1)
            issuer, form, filed, path = tail.strip().rsplit("|", 3)
            if form == FORM:
                m = SEC_PATH.fullmatch(path)
                if not m or m[1] != cik or filed != day:
                    raise ValueError("master row inconsistent with index date or CIK")
                rows.append({"cik": cik.zfill(10), "issuer": issuer, "filed": filed,
                             "accession": m[2], "path": path})
    return sorted(rows, key=lambda x: x["accession"])


def parse_form_paths(raw, day):
    """Separate index layout and grouping; confirm membership by submission path."""
    result = []
    for line in raw.decode("latin1").split("\n"):
        if re.match(r"^10-K/A\s", line):
            cik, filed, path = line.rsplit(None, 3)[1:]
            m = SEC_PATH.fullmatch(path)
            if not m or m[1] != cik or filed != day:
                raise ValueError("form row inconsistent with index date or CIK")
            result.append(path)
    return sorted(result)


def primary_document(raw, name):
    """Extract the unique primary amendment from EDGAR's SGML submission."""
    bodies = []
    for block in raw.split(b"<DOCUMENT>")[1:]:
        header, marker, rest = block.partition(b"<TEXT>")
        if marker and re.search(rb"(?m)^<TYPE>10-K/A\s*$", header):
            match = re.search(rb"(?m)^<FILENAME>([^\r\n]+)", header)
            body, end, _ = rest.partition(b"</TEXT>")
            if match and match[1].strip().decode("ascii") == name and end:
                bodies.append(body)
    if len(bodies) != 1:
        raise ValueError("submission missing a unique primary 10-K/A document")
    return bodies[0]


def tag_state(facts):
    """Conflicting or missing DEI evidence is unknown, not unchecked."""
    values = set(facts)
    if values and values <= {"true", "1"}:
        return "checked"
    if values and values <= {"false", "0"}:
        return "unchecked"
    return "unknown"


def extract_dei(raw):
    out = {ERROR: [], RECOVERY: []}
    for fact in ElementTree.fromstring(raw):
        m = DEI.fullmatch(fact.tag)
        if m and m[1] in out:
            out[m[1]].append((fact.text or "").strip())
    return out


def reconcile(facts, cover):
    tag = tag_state(facts)
    if facts and tag == "unknown":
        return "unknown"  # invalid or conflicting present facts
    if tag == "unknown":
        return cover
    if cover == "unknown" or cover == tag:
        return tag
    return "unknown"


def accession_base(row):
    return f"{SEC}edgar/data/{int(row['cik'])}/{row['accession'].replace('-', '')}/"


def analyze(data, raw_dir=None):
    if data["schema"] != SCHEMA or tuple(d["day"] for d in data["indices"]) != DAYS:
        raise ValueError("wrong frame")
    observations, seen = [], set()
    for index in data["indices"]:
        day = index["day"]
        expected = index["filings"]
        if raw_dir is not None:
            raw = {}
            for kind in ("master", "form"):
                raw[kind] = (raw_dir / f"{kind}.{day}.idx").read_bytes()
                if sha256(raw[kind]).hexdigest() != index[f"{kind}_sha256"]:
                    raise ValueError(f"{kind} {day} SHA-256 mismatch")
            if parse_master(raw["master"], day) != [row["index_row"] for row in expected]:
                raise ValueError("master replay differs from retained frame")
            if parse_form_paths(raw["form"], day) != sorted(row["index_row"]["path"] for row in expected):
                raise ValueError("form index membership differs from retained frame")
        for entry in expected:
            row = entry["index_row"]
            accession = row["accession"]
            m = SEC_PATH.fullmatch(row["path"])
            if (not m or row["filed"] != day or row["cik"] != m[1].zfill(10)
                    or accession != m[2] or accession in seen):
                raise ValueError("invalid or repeated accession")
            seen.add(accession)
            if set(entry["dei"]) != {ERROR, RECOVERY} or set(entry["cover"]) != {ERROR, RECOVERY}:
                raise ValueError("invalid cover/DEI fields")
            if not re.fullmatch(r"[A-Za-z0-9_.-]+\.htm", entry["primary"]):
                raise ValueError("invalid primary filename")
            if any(value not in STATES for value in entry["cover"].values()):
                raise ValueError("invalid cover state")
            if raw_dir is not None:
                primary = primary_document((raw_dir / f"{accession}.txt").read_bytes(), entry["primary"])
                instance = (raw_dir / f"{accession}.xml").read_bytes()
                for material, key in ((primary, "primary_sha256"), (instance, "instance_sha256")):
                    if sha256(material).hexdigest() != entry[key]:
                        raise ValueError(f"{accession} {key} mismatch")
                if extract_dei(instance) != entry["dei"]:
                    raise ValueError("DEI replay differs from retained frame")
            evidence = {field: {
                "tag": tag_state(facts), "cover": entry["cover"][field],
                "screen": reconcile(facts, entry["cover"][field]),
            } for field, facts in entry["dei"].items()}
            observations.append({**row, "evidence": evidence, "reason_reported": entry["reason_reported"],
                                 "primary_url": accession_base(row) + entry["primary"]})
    counts = {}
    for field in (ERROR, RECOVERY):
        counts[field] = {}
        for method in ("tag", "cover", "screen"):
            counter = Counter(row["evidence"][field][method] for row in observations)
            counts[field][method] = {s: counter[s] for s in STATES}
    return {
        "schema": SCHEMA, "form": FORM, "filing_dates": list(DAYS),
        "filings_by_date": {d["day"]: len(d["filings"]) for d in data["indices"]},
        "filings": observations, "counts": counts,
        "outcome_denominator": None,
        "limits": "Filing-level screening only; absence and unchecked are not recovery outcomes.",
    }


def report(raw_dir=None):
    raw = INPUT.read_bytes()
    out = analyze(json.loads(raw), raw_dir)
    out["input_sha256"] = sha256(raw).hexdigest()
    return out


if __name__ == "__main__":
    if len(sys.argv) > 2:
        raise SystemExit("usage: python -m empirical.restatement_filing_frame.assay [raw_dir]")
    print(json.dumps(report(Path(sys.argv[1]) if len(sys.argv) == 2 else None),
                     indent=2, sort_keys=True))
