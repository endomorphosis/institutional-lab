"""Reconcile counted selections, not unrecorded under/over classifications."""
import argparse
from collections import Counter
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess

from empirical.sf2021_recall_cvr.benchmark import ROOT as SF_ROOT, overlap

ROOT = Path(__file__).parent
ROWS = ("YES", "NO", "no_valid_recall")
TOP = ("LARRY A ELDER", "KEVIN PAFFRATH")
COLS = (*TOP, "other_valid", "no_valid_replacement")
WRITES = {"ROXANNE", "STACY SMITH", "MAJOR WILLIAMS", "THUY E HUGENS",
          "MIKI HABRYN", "VINCE LUNDGREN", "VIVEK B MOHAN"}
CONTESTS = ("Shall GAVIN NEWSOM be recalled (removed) from the office of Governor?",
            "Candidate To Succeed Gavin Newsom If Recalled")
META = ("CvrNumber", "TabulatorNum", "BatchId", "RecordId", "ImprintedId",
        "CountingGroup", "PrecinctPortion", "BallotType", "ImagePath", "SessionType",
        "VoterFlag", "Modified", "CardInfo", "PdfName", "UniqueVotingIdentifier",
        "VotingSessionIdentifier")


def name(raw):
    return " ".join(raw.upper().replace(".", "").split())


def pinned(directory, key):
    spec = json.loads((ROOT / "sources.json").read_text())[key]
    path = directory / spec["local_name"]
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    if path.stat().st_size != spec["bytes"] or h.hexdigest() != spec["sha256"]:
        raise ValueError(f"{key}: source pin mismatch")
    return path


def parse_summary(text):
    """Read the fixed two-page layout, checking all 53 named totals."""
    front, sep, body = text.partition(CONTESTS[0])
    question, sep2, candidate = body.partition(CONTESTS[1])
    if not sep or not sep2:
        raise ValueError("Both certified contests are required")

    def only(regex, block):
        values = re.findall(regex, block, flags=re.MULTILINE)
        if len(values) != 1:
            raise ValueError("Expected one certified margin")
        return int(values[0].replace(",", ""))

    n = only(r"^Voters Cast: ([\d,]+) of ", front)
    statuses = []
    for block in (question, candidate):
        if only(r"^Times Cast +([\d,]+) / ", block) != n:
            raise ValueError("Contest turnout mismatch")
        statuses.append({key: only(fr"^{label} +([\d,]+)", block) for key, label in
                         (("undervote", "Undervotes"), ("overvote", "Overvotes"),
                          ("valid", "Total Votes"))})
        if sum(statuses[-1].values()) != n:
            raise ValueError("Certified status totals disagree")
    yesno = {r: only(fr"^{r} +([\d,]+)", question) for r in ROWS[:2]}
    if sum(yesno.values()) != statuses[0]["valid"]:
        raise ValueError("Certified recall counts disagree")

    for left, right in (
        ('ARMANDO "MANDO"', "PEREZ-SERRATO"),
        ("DAVID ALEXANDER", "BRAMANTE"),
        ('JEREMIAH "JEREMY"', "MARCINIAK"),
    ):
        candidate, count = re.subn(
            fr"^{re.escape(left)}\n( +[A-Z]+ +[\d,]+ +[\d.]+%)\n{right}$",
            lambda m: f"{left} {right}{m[1]}", candidate, flags=re.MULTILINE,
        )
        if count != 1:
            raise ValueError("Expected one wrapped candidate label")
    votes = {}
    write_in_total = only(r"^Write-in +([\d,]+) +[\d.]+%$", candidate)
    for label, amount in re.findall(
        r"^([A-Z][^\n]*?) +(?:GRN|NPP|REP|DEM|LIB|WRITE-IN) +([\d,]+) +[\d.]+%$",
        candidate, flags=re.MULTILINE,
    ):
        label = name(label)
        if label in votes:
            raise ValueError("Repeated candidate")
        votes[label] = int(amount.replace(",", ""))
    if (len(votes) != 53 or sum(votes.values()) != statuses[1]["valid"]
        or not WRITES <= votes.keys() or write_in_total != sum(votes[k] for k in WRITES)):
        raise ValueError("Certified candidate/write-in totals disagree")
    return n, yesno, statuses, votes, write_in_total


def count_export(path):
    joint, modified = Counter(), Counter()
    seen, seen_cvr = set(), set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        csv_rows = csv.reader(f, strict=True)
        version, headings, choices, metadata = (next(csv_rows, ()) for _ in range(4))
        if (len(version) != 72 or version[:2] != ["20210914", "5.10.50.85"]
            or len(headings) != 72 or len(choices) != 72 or len(metadata) != 72
            or tuple(metadata[:16]) != META or tuple(choices[16:18]) != ROWS[:2]
            or [" ".join(x.split()) for x in headings[16:]] !=
               [f"{CONTESTS[0]} (Vote For=1)"] * 2 + [f"{CONTESTS[1]} (Vote For=1)"] * 54):
            raise ValueError("Unexpected export schema")
        candidates = tuple(name(s) for s in choices[18:])
        if (len(set(candidates)) != 54 or candidates[46] != "WRITE-IN"
            or set(candidates[47:]) != WRITES or not set(TOP) <= set(candidates[:46])):
            raise ValueError("Unexpected candidate roster")
        totals = dict.fromkeys((s for s in candidates if s != "WRITE-IN"), 0)
        for row in csv_rows:
            if len(row) != 72 or row[10] != "1" or row[11] not in ("0", "1"):
                raise ValueError("Invalid row width or record flags")
            key = tuple(row[1:4])
            if not all(key) or not row[0] or key in seen or row[0] in seen_cvr:
                raise ValueError("Missing or repeated ballot key")
            seen.add(key)
            seen_cvr.add(row[0])
            binary = row[16:]
            if any(x not in ("0", "1") for x in binary) or row[64] != "0":
                raise ValueError("Unexpected choice flag or unresolved generic write-in")
            first = [i for i, x in enumerate(binary[:2]) if x == "1"]
            second = [c for c, x in zip(candidates, binary[2:]) if x == "1"]
            if len(first) > 1 or len(second) > 1:
                raise ValueError("Multiple counted candidate flags in a contest")
            r = ROWS[first[0]] if first else ROWS[2]
            if second:
                c = second[0]
                totals[c] += 1
                bucket = c if c in TOP else "other_valid"
            else:
                bucket = "no_valid_replacement"
            joint[r, bucket] += 1
            modified[row[11]] += 1
    return totals, joint, dict(modified)


def ratio(num, den):
    frac = Fraction(num, den)
    return {"num": frac.numerator, "den": frac.denominator}


def comparison(n, no, valid, both, sf):
    sf_no = sf["certified_recall_margins"]["NO"]
    sf_valid = sf["certified_replacement_status_margins"]["valid"]
    sf_both = sf["no_and_any_valid_replacement"]["observed"]
    sf_rate = Fraction(sf_both, sf_valid)
    reciprocal_rate = Fraction(sf_both, sf_no)
    lo, hi = max(0, no + valid - n), min(no, valid)
    sf_lo = sf["no_and_any_valid_replacement"]["marginal_bounds"][0]
    return {
        "definition": "Descriptive one-rate transfer from San Francisco to El Dorado, not a causal model",
        "no_given_valid_replacement": {
            "san_francisco": ratio(sf_both, sf_valid), "el_dorado": ratio(both, valid),
            "el_dorado_bounds": [ratio(lo, valid), ratio(hi, valid)],
            "sf_transfer_outside_el_dorado_bounds": not lo <= sf_rate * valid <= hi,
            "sf_margin_floor_exceeds_el_dorado_ceiling": Fraction(sf_lo, sf_valid) > Fraction(hi, valid),
            "sf_minus_el_dorado_percentage_points": ratio(100 * (sf_rate - Fraction(both, valid)), 1),
        },
        "valid_replacement_given_no": {
            "san_francisco": ratio(sf_both, sf_no), "el_dorado": ratio(both, no),
            "el_dorado_bounds": [ratio(lo, no), ratio(hi, no)],
            "sf_transfer_outside_el_dorado_bounds": not lo <= reciprocal_rate * no <= hi,
            "sf_minus_el_dorado_percentage_points": ratio(100 * (reciprocal_rate - Fraction(both, no)), 1),
        },
    }


def run(directory):
    raw, summary = (pinned(directory, key) for key in ("cvr", "summary"))
    n, yesno, statuses, votes, write_in_total = parse_summary(subprocess.run(
        ["pdftotext", "-layout", str(summary), "-"], check=True, capture_output=True, text=True,
    ).stdout)
    totals, joint, modified = count_export(raw)
    row_totals = {r: sum(joint[r, c] for c in COLS) for r in ROWS}
    invalid_rec, invalid_rep = (s["undervote"] + s["overvote"] for s in statuses)
    if (dict(totals) != votes or sum(modified.values()) != n
        or row_totals != {**yesno, ROWS[2]: invalid_rec}
        or sum(joint[r, COLS[3]] for r in ROWS) != invalid_rep
        or sum(joint[r, c] for r in ROWS for c in COLS[:3]) != statuses[1]["valid"]):
        raise ValueError("Export does not match certified margins at observable resolution")
    sf = json.loads((SF_ROOT / "report.json").read_text())
    any_valid = statuses[1]["valid"]
    no = yesno["NO"]
    both = sum(joint["NO", c] for c in COLS[:3])
    return {
        "election": "2021-09-14 California gubernatorial recall, El Dorado County",
        "scope": "One exported counted record per ballot; no valid combines under- and overvotes",
        "turnout": n, "export_modified_flag_counts": modified,
        "certified_recall_counts": {**yesno, **statuses[0]},
        "certified_replacement_status_margins": statuses[1],
        "source_link_resolution": "valid counted flag versus no valid choice; no joint split of invalid reasons",
        "reconciled_named_candidate_margins": votes, "certified_write_in_subtotal": write_in_total,
        "countywide_joint_table": {r: {c: joint[r, c] for c in COLS} for r in ROWS},
        "no_and_any_valid_replacement": overlap(n, no, any_valid, both),
        "no_and_named_replacement": {c: overlap(n, no, votes[c], joint["NO", c]) for c in TOP},
        "comparison_with_prior_san_francisco_report": comparison(n, no, any_valid, both, sf),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.source_dir), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
