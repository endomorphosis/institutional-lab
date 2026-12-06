"""Reconcile both recall questions from certified current cards, aggregate only."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile

ROOT = Path(__file__).parent
ROWS = ("YES", "NO", "undervote", "overvote")
INVALID = ROWS[2:]
TOP = ("KEVIN PAFFRATH", "LARRY A. ELDER")
COLS = (*TOP, "other_valid", *INVALID)


def pinned(source_dir, key):
    spec = json.loads((ROOT / "sources.json").read_text())[key]
    path = source_dir / spec["local_name"]
    digest = hashlib.new(spec["algorithm"])
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != spec["digest"] or path.stat().st_size != spec["bytes"]:
        raise ValueError(f"{key}: source pin mismatch")
    return path


def parse_summary(text):
    """Parse the fixed certified report layout, including qualified write-ins."""
    initial, sep, remainder = text.partition("RECALL GOVERNOR QUESTION")
    question, sep2, candidate = remainder.partition("Recall Governor Candidates")
    if not sep or not sep2:
        raise ValueError("Both printed contests are required")

    def only(pattern, block):
        values = re.findall(pattern, block, flags=re.MULTILINE)
        if len(values) != 1:
            raise ValueError("Expected one printed summary margin")
        return int(values[0].replace(",", ""))

    n = only(r"^\s*Total +([\d,]+) +[\d,]+ +[\d.]+%", initial)
    margins = {k: only(fr"^{label} +([\d,]+)", question) for k, label in
               zip(ROWS, ("YES", "NO", "Undervotes", "Overvotes"))}
    if sum(margins.values()) != n or sum(margins[k] for k in ROWS[:2]) != only(
        r"^Total Votes +([\d,]+)", question
    ):
        raise ValueError("Printed recall totals disagree")
    invalid = {k: only(fr"^{k.capitalize()}s +([\d,]+)", candidate) for k in INVALID}
    valid = only(r"^Total Votes +([\d,]+)", candidate)
    # Three known wrapped labels: the vote is printed on an intervening line.
    for left, right in (
        ('ARMANDO "MANDO"', "PEREZ-SERRATO"),
        ("DAVID ALEXANDER", "BRAMANTE"),
        ('JEREMIAH "JEREMY"', "MARCINIAK"),
    ):
        candidate, count = re.subn(
            fr"^{re.escape(left)}\n( +[\d,]+ +[\d.]+%)\n{right}$",
            lambda m: f"{left} {right}{m[1]}", candidate, flags=re.MULTILINE,
        )
        if count != 1:
            raise ValueError("Expected one wrapped candidate label")
    votes = {}
    write_in_total = None
    for label, amount in re.findall(
        r"^([A-Z][^\n]*?) +([\d,]+) +[\d.]+%$", candidate, flags=re.MULTILINE
    ):
        label = label.strip()
        amount = int(amount.replace(",", ""))
        if label == "Write-in":
            if write_in_total is not None:
                raise ValueError("Repeated write-in total")
            write_in_total = amount
            continue
        label = re.sub(r" +WRITE-IN$", "", label)
        if label in votes:
            raise ValueError("Repeated candidate")
        votes[label] = amount
    if (len(votes) != 53 or sum(votes.values()) != valid or valid + sum(invalid.values()) != n
        or write_in_total != sum(votes[k] for k in (
            "MAJOR WILLIAMS", "MIKI HABRYN", "ROXANNE", "STACY SMITH",
            "VIVEK B. MOHAN", "THUY E. HUGENS", "VINCE LUNDGREN",
        ))
    ):
        raise ValueError("Printed replacement margins disagree")
    return n, margins, valid, invalid, votes


def classify(contest, permitted):
    active = [m for m in contest["Marks"] if m["IsVote"] is True]
    if any(type(m["IsVote"]) is not bool for m in contest["Marks"]):
        raise ValueError("Nonboolean vote flag")
    flags = (contest["Undervotes"], contest["Overvotes"], len(active))
    if any(type(x) is not int for x in flags[:2]):
        raise ValueError("Invalid contest count flag")
    if flags == (1, 0, 0):
        return "undervote"
    if flags == (0, 1, 0):
        return "overvote"
    if flags != (0, 0, 1):
        raise ValueError("Inconsistent contest status")
    mark = active[0]
    if mark["Rank"] != 1 or mark["IsAmbiguous"] is not False:
        raise ValueError("Unexpected active mark")
    if mark["CandidateId"] not in permitted:
        raise ValueError("Invalid active candidate")
    return permitted[mark["CandidateId"]]


def choose_current(session):
    states = [(key, session[key]) for key in ("Original", "Modified") if key in session]
    if "Original" not in session or any(type(s["IsCurrent"]) is not bool for _, s in states):
        raise ValueError("Invalid state flags")
    current = [(key, s) for key, s in states if s["IsCurrent"]]
    if len(current) != 1:
        raise ValueError("Expected exactly one current state")
    key, state = current[0]
    cards = state["Cards"]
    if len(cards) != 1 or cards[0]["PaperIndex"] != 0:
        raise ValueError("Expected one first card with both questions")
    contests = cards[0]["Contests"]
    by_id = {c["Id"]: c for c in contests}
    if len(contests) != 2 or by_id.keys() != {1, 2}:
        raise ValueError("Expected both contests on the same card")
    return key, by_id


def count_archive(path):
    selections = {1: {}, 2: {}}
    totals, current_counts, joint = Counter(), Counter(), Counter()
    seen = set()  # Internal duplicate check only; no identifier is emitted.
    with ZipFile(path) as archive:
        def read(name):
            return json.loads(archive.read(name))

        names = archive.namelist()
        parts = [n for n in names if re.fullmatch(r"CvrExport_[0-9]+\.json", n)]
        if len(names) != len(set(names)) or set(parts) != {f"CvrExport_{i}.json" for i in range(7053)}:
            raise ValueError("Unexpected archive inventory")
        contests = read("ContestManifest.json")["List"]
        if {(c["Id"], c["VoteFor"], c["NumOfRanks"]) for c in contests} != {
            (1, 1, 0), (2, 1, 0)
        } or len(contests) != 2:
            raise ValueError("Expected two single-selection contests")
        for record in read("CandidateManifest.json")["List"]:
            if record["Type"] == "WriteIn":
                continue  # Unresolved write-in is not a valid named candidate.
            if record["Type"] not in {"Regular", "QualifiedWriteIn"}:
                raise ValueError("Unexpected candidate type")
            by_id = selections[record["ContestId"]]
            if record["Id"] in by_id or record["Description"] in by_id.values():
                raise ValueError("Duplicate candidate in manifest")
            by_id[record["Id"]] = record["Description"]
        if set(selections[1].values()) != {"YES", "NO"} or len(selections[2]) != 53:
            raise ValueError("Unexpected candidate manifest")
        totals.update({name: 0 for name in (*selections[2].values(), *INVALID)})
        for part in parts:
            shard = read(part)
            if shard["ElectionId"] != "San Francisco Gubernatorial Recall":
                raise ValueError("Unexpected election label")
            for session in shard["Sessions"]:
                key = tuple(session[f] for f in ("TabulatorId", "BatchId", "RecordId"))
                if key in seen:
                    raise ValueError("Duplicate CVR session")
                seen.add(key)
                state, contests = choose_current(session)
                current_counts[state] += 1
                recall = classify(contests[1], selections[1])
                replacement = classify(contests[2], selections[2])
                totals[replacement] += 1
                bucket = replacement if replacement in (*TOP, *INVALID) else "other_valid"
                joint[recall, bucket] += 1
    return current_counts, totals, joint


def overlap(n, recall, replacement, observed):
    if not (0 <= recall <= n and 0 <= replacement <= n):
        raise ValueError("Invalid overlap margins")
    low, high = max(0, recall + replacement - n), min(recall, replacement)
    if not low <= observed <= high:
        raise ValueError("Observed joint count outside its marginal bounds")

    def cells(x):
        return [x, recall - x, replacement - x, n - recall - replacement + x]

    return {"marginal_bounds": [low, high], "endpoint_tables": [cells(low), cells(high)],
            "observed": observed, "observed_table": cells(observed)}


def run(source_dir):
    raw = pinned(source_dir, "cvr")
    summary = pinned(source_dir, "summary")
    summary_text = subprocess.run(
        ["pdftotext", "-layout", str(summary), "-"], check=True, capture_output=True, text=True
    ).stdout
    n, recall, valid, invalid, votes = parse_summary(summary_text)
    current, counts, joint = count_archive(raw)
    if (sum(current.values()) != n or dict(counts) != votes | invalid
        or {r: sum(joint[r, c] for c in COLS) for r in ROWS} != recall
    ):
        raise ValueError("CVR does not reconcile to all printed margins")
    table = {r: {c: joint[r, c] for c in COLS} for r in ROWS}
    any_valid_col = COLS[:3]
    return {
        "election": "2021-09-14 California gubernatorial recall, San Francisco only",
        "unit": "one counted CVR session with both contests on its current first ballot card",
        "turnout": n,
        "current_by_version": dict(current),
        "reconciled_named_candidate_margins": votes,
        "certified_recall_margins": recall,
        "certified_replacement_status_margins": {"valid": valid, **invalid},
        "citywide_joint_table": table,
        "overlap_cell_order": ["both", "No only", "replacement category only", "neither"],
        "no_and_any_valid_replacement": overlap(
            n, recall["NO"], valid, sum(table["NO"][c] for c in any_valid_col)
        ),
        "no_and_named_replacement": {
            name: overlap(n, recall["NO"], votes[name], table["NO"][name]) for name in TOP
        },
        "valid_replacement_by_recall_status": {
            r: {"num": sum(table[r][c] for c in any_valid_col), "den": recall[r]} for r in ROWS
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run(args.source_dir), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
