"""Audit the annual archive's recorded children, not their legal eligibility."""

import argparse
import csv
import hashlib
import json
from pathlib import Path

from .natural_ends import load as load_terminal
from .ruler_records import TAB_SHA256, _int, _validate, load_extract

ROOT = Path(__file__).resolve().parents[2] / "validation" / "succession_child_support"
FIELDS = ("polity", "reign", "living_children", "oldest_year_difference", "oldest_birth_year_ties")
AGES = (17, 18, 19)


def source_rows(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != TAB_SHA256:
        raise ValueError("archival TSV SHA-256 mismatch")
    rows = []
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            if _int(r["dum_interregnum"]) or not (_int(r["reign_end"]) and _int(r["naturaldeath"])):
                continue
            ages = [_int(r["year"]) - _int(r[f"child{i}_birth"]) for i in range(1, 21)
                    if _validate(_int(r[f"child_{i}"]))]
            n = _int(r["children_all"])
            if n != len(ages) or any(a < 0 for a in ages):
                raise ValueError("archive living-child total or birth year inconsistent")
            oldest = max(ages, default=None)
            rows.append((_int(r["id_country"]), _int(r["id_reign"]), n, oldest, ages.count(oldest)))
    return tuple(sorted(rows))


def load(path=ROOT / "child_support.csv"):
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        if tuple(next(reader)) != FIELDS:
            raise ValueError("unexpected child support schema")
        return tuple(tuple(int(x) if x != "" else None for x in row) for row in reader)


def evaluate(rows, terminal, records):
    natural = {key for key, (death, _kin) in terminal.items() if death}
    archive = {(r.polity, r.reign): r for r in records if r.terminal_observed}
    keys = [(p, r) for p, r, *_ in rows]
    if len(set(keys)) != len(keys) or set(keys) != natural or natural - set(archive):
        raise ValueError("child records must match every natural-death terminal row exactly")
    grouped = [[], []]
    for p, r, n, oldest, ties in rows:
        if ((n == 0 and (oldest is not None or ties != 0)) or
                (n != 0 and (oldest is None or oldest < 0 or not 1 <= ties <= n))):
            raise ValueError("invalid archived-child summary")
        grouped[archive[p, r].final_primogeniture].append((n, oldest, ties, terminal[p, r][1]))

    def summary(group):
        def screen(age):
            passed = [(ties, kin) for _, oldest, ties, kin in group if oldest is not None and oldest >= age]
            return dict(possible_recorded_adult_child=len(passed), also_coded_close_family=sum(k for _, k in passed),
                        oldest_birth_year_tied=sum(t > 1 for t, _ in passed))
        return dict(n=len(group), no_recorded_living_child=sum(n == 0 for n, *_ in group),
                    close_family_but_no_recorded_living_child=sum(k for n, _, _, k in group if n == 0),
                    by_minimum_birth_year_difference={str(age): screen(age) for age in AGES})

    return dict(pooled=summary(grouped[0] + grouped[1]),
                by_terminal_label={str(i): summary(g) for i, g in enumerate(grouped)})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-tsv", type=Path)
    args = parser.parse_args()
    if args.source_tsv:
        import sys
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(source_rows(args.source_tsv))
    else:
        print(json.dumps(evaluate(load(), load_terminal(), load_extract()), indent=2, sort_keys=True))
