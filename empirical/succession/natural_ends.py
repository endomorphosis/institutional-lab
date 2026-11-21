"""Describe terminal event and successor-kin codes without inferring selector rules."""
import argparse
import csv
from collections import Counter
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path

from .ruler_records import TAB_SHA256, _int, _validate, load_extract

ROOT = Path(__file__).resolve().parents[2] / "validation/succession_natural_ends"
FIELDS = ("polity", "reign", "natural_death", "successor_close_family")


def read_source(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != TAB_SHA256:
        raise ValueError("archival TSV SHA-256 mismatch")
    result = {}
    with path.open(encoding="utf-8", newline="") as stream:
        for r in csv.DictReader(stream, delimiter="\t"):
            if _int(r["dum_interregnum"]):
                continue
            natural = _validate(_int(r["naturaldeath"]))
            if not _int(r["reign_end"]):
                if natural:
                    raise ValueError("nonterminal natural death")
                continue
            key = _int(r["id_country"]), _int(r["id_reign"])
            if key in result:
                raise ValueError("duplicate terminal row")
            result[key] = (natural, _validate(_int(r["successor_closefamily"])))
    return result


def write_extract(rows, stream):
    out = csv.writer(stream, lineterminator="\n")
    out.writerow(FIELDS)
    for key, outcomes in sorted(rows.items()):
        out.writerow((*key, *outcomes))


def load(path=ROOT / "terminal_codes.csv"):
    result = {}
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames) != FIELDS:
            raise ValueError("unexpected terminal extract schema")
        for r in reader:
            key = int(r["polity"]), int(r["reign"])
            if key in result:
                raise ValueError("duplicate terminal key")
            result[key] = tuple(_validate(int(r[f])) for f in FIELDS[2:])
    return result


def evaluate(terminal, records):
    seen = {(r.polity, r.reign): r for r in records if r.terminal_observed}
    if set(terminal) != set(seen):
        raise ValueError("terminal projection must join one-to-one")
    table = Counter()
    natural_labels = Counter()
    for key, (natural, kin) in terminal.items():
        record = seen[key]
        pair = (record.authors_deposition, record.dow_deposition)
        if natural and any(pair):
            raise ValueError("pinned source natural death and deposition unexpectedly overlap")
        category = ("natural_death" if natural else
                    {(1, 1): "deposed_both", (1, 0): "deposed_authors_only",
                     (0, 1): "deposed_dow_only", (0, 0): "neither_coded"}[pair])
        table[category, kin] += 1
        if natural:
            natural_labels[record.final_primogeniture, kin] += 1

    def summarize(counts, category):
        close = counts[category, 1]
        total = close + counts[category, 0]
        return dict(n=total, close_family=close, close_family_share=F(close, total) if total else None)

    return dict(terminal_observed=len(terminal), excluded_no_terminal=len(records) - len(seen),
                successor_by_terminal_codes={
                    name: summarize(table, name) for name in
                    ("natural_death", "deposed_both", "deposed_authors_only", "deposed_dow_only", "neither_coded")},
                natural_death_successor_by_archived_terminal_primogeniture_label={
                    str(label): summarize(natural_labels, label) for label in (0, 1)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-tsv", type=Path)
    args = parser.parse_args()
    if args.source_tsv:
        import sys
        write_extract(read_source(args.source_tsv), sys.stdout)
    else:
        print(json.dumps(evaluate(load(), load_extract()), default=str, indent=2, sort_keys=True))
