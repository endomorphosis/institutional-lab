"""Conservative audit of year-only compatibility, never a genealogy matcher."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

from .ruler_records import TAB_SHA256, _int, _validate

ROOT = Path(__file__).resolve().parents[2] / "validation" / "succession_link_screen"
FIELDS = ("polity", "former_reign", "next_reign", "terminal_label", "status",
          "successor_code", "predecessor_code", "matches_living_birth_year",
          "matches_unique_oldest_18_and_both_kin")


def extract(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != TAB_SHA256:
        raise ValueError("archival TSV SHA-256 mismatch")
    starts = {}
    endings = []
    with path.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            year, asc, polity, order = (_int(r[k]) for k in ("year", "ascension", "id_country", "order"))
            if year == asc:
                if (polity, order) in starts:
                    raise ValueError("duplicate purported next reign at accession")
                starts[polity, order] = r
            if _int(r["reign_end"]) and _int(r["naturaldeath"]) and not _int(r["dum_interregnum"]):
                endings.append((polity, order, year, r))
    out = []
    for polity, order, year, r in endings:
        first = _int(r["id_reign"])
        label = _validate(_int(r["primogeniture"]))
        kin_out = _validate(_int(r["successor_closefamily"]))
        nxt = starts.get((polity, order + 1))
        nxt_id, kin_in, matches, unique = "", "", "", ""
        if nxt is None:
            status = "no_observed_next_order_accession"
        else:
            nxt_id = _int(nxt["id_reign"])
            if _int(nxt["dum_interregnum"]):
                status = "next_order_interregnum"
            elif year != _int(nxt["year"]):
                status = "next_order_different_calendar_year"
            else:
                kin_in = _validate(_int(nxt["predecessor_closefamily"]))
                born = nxt["birth"]
                if born in ("", "."):
                    status = "missing_successor_birth_year"
                else:
                    status = "birth_year_comparable"
                    year_birth = _int(born)
                    living = [_int(r[f"child{i}_birth"]) for i in range(1, 21)
                              if _validate(_int(r[f"child_{i}"]))]
                    matches = int(year_birth in living)
                    unique = int(bool(living) and
                                 min(living) == year_birth and living.count(year_birth) == 1 and
                                 year - year_birth >= 18 and kin_out == kin_in == 1)
        out.append((polity, first, nxt_id, label, status, kin_out, kin_in, matches, unique))
    return sorted(out)


def load(path=ROOT / "screen.csv"):
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if tuple(reader.fieldnames) != FIELDS:
            raise ValueError("unexpected linkage screen schema")
        return tuple(reader)


def report(rows):
    keys = [(r["polity"], r["former_reign"]) for r in rows]
    if len(set(keys)) != len(keys):
        raise ValueError("duplicate former reign")
    same_year = [r for r in rows if r["predecessor_code"] != ""]
    comparable = [r for r in same_year if r["matches_living_birth_year"] != ""]
    return dict(natural_death_ends=len(rows), statuses=dict(Counter(r["status"] for r in rows)),
                same_year_links=len(same_year),
                direction_flags_disagree=sum(r["successor_code"] != r["predecessor_code"] for r in same_year),
                comparable_birth_years=len(comparable),
                matches_any_living_child_birth_year=sum(r["matches_living_birth_year"] == "1" for r in comparable),
                matching_but_outgoing_nonkin=sum(r["matches_living_birth_year"] == "1" and r["successor_code"] == "0"
                                                for r in comparable),
                unique_oldest_18_and_both_kin=sum(r["matches_unique_oldest_18_and_both_kin"] == "1"
                                                  for r in comparable),
                strict_by_terminal_label={str(label): sum(
                    r["terminal_label"] == str(label) and r["matches_unique_oldest_18_and_both_kin"] == "1"
                    for r in comparable) for label in (0, 1)})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-tsv", type=Path)
    args = p.parse_args()
    if args.source_tsv:
        import sys
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(FIELDS)
        w.writerows(extract(args.source_tsv))
    else:
        print(json.dumps(report(load()), sort_keys=True, indent=2))
