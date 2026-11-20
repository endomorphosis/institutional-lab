"""Keep the actor in a deposition separate from the subsequent beneficiary."""

import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path
import sys

from .ruler_records import _int, load_extract, read_source

ROOT = Path(__file__).resolve().parents[2] / "validation" / "succession_kin_roles"
COLUMNS = ("polity", "reign", "close_family_actor", "close_family_successor")


def project(path):
    records = read_source(path)  # verifies archival SHA and terminal semantics
    with path.open(encoding="utf-8", newline="") as f:
        actors = []
        for r in csv.DictReader(f, delimiter="\t"):
            actor, successor = map(_int, (r["deposedcat_perp"], r["deposedcat_succ"]))
            if not _int(r["deposed_our"]):
                if actor or successor:
                    raise ValueError("role on a source row without the authors' event")
                continue
            if actor not in (1, 2) or successor not in (1, 2):
                raise ValueError("unexpected positive-event role code")
            actors.append((*map(_int, (r["id_country"], r["id_reign"])),
                           int(actor == 1), int(successor == 1)))
    validate(records, actors)
    return tuple(sorted(actors))


def load_roles(path=ROOT / "roles.csv"):
    with path.open(encoding="utf-8", newline="") as f:
        r = csv.reader(f)
        if tuple(next(r)) != COLUMNS:
            raise ValueError("unexpected role extract schema")
        return tuple(tuple(int(v) for v in row) for row in r)


def validate(records, pairs):
    roles = {}
    for polity, reign, actor, successor in pairs:
        key = polity, reign
        if key in roles or actor not in (0, 1) or successor not in (0, 1):
            raise ValueError("duplicate event or nonbinary role")
        roles[key] = actor, successor
    if set(roles) != {(r.polity, r.reign) for r in records
                      if r.terminal_observed and r.authors_deposition}:
        raise ValueError("role extract does not match observed authors' terminal events")
    return roles


def agreement(events):
    matrix = [[0, 0], [0, 0]]
    for a, b in events:
        matrix[a][b] += 1
    n = sum(map(sum, matrix))
    return {"actor_by_successor_matrix_0_1": matrix, "events": n,
            "disagreement": matrix[0][1] + matrix[1][0],
            "coded_close_actor_events": sum(matrix[1]),
            "counts_using_close_successor_as_proxy": matrix[0][1] + matrix[1][1]}


def evaluate(records, pairs):
    records = tuple(records)
    roles = validate(records, pairs)
    cohorts = {}
    for label in (0, 1):
        cohort = tuple(r for r in records if r.first == r.accession
                       and r.initial_primogeniture == label)
        outcomes = {}
        for h in (1, 5, 10):
            at_h = tuple(r for r in cohort if r.last-r.accession+1 <= h)
            info = agreement(roles[r.polity, r.reign] for r in at_h if r.authors_deposition)
            unknown = sum(not r.terminal_observed and r.last-r.accession+1 < h for r in at_h)
            n = len(cohort)
            count = info["coded_close_actor_events"]
            outcomes[h] = dict(info, cohort_n=n, unresolved_before_horizon=unknown,
                               close_actor_share_bounds=[Fraction(count,n),Fraction(count+unknown,n)],
                               unknowns_cannot_be_assigned_to_both_actor_categories_at_once=True)
        cohorts[label] = outcomes
    return {"all_observed_events": agreement(roles.values()),
            "accession_labels_and_inclusive_year_bins": cohorts,
            "endpoint": "authors' terminal deposition coding only"}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write-extract-from-tsv", type=Path)
    args = p.parse_args()
    if args.write_extract_from_tsv:
        w = csv.writer(sys.stdout, lineterminator="\n")
        w.writerow(COLUMNS)
        w.writerows(project(args.write_extract_from_tsv))
    else:
        print(json.dumps(evaluate(load_extract(), load_roles()), indent=2, sort_keys=True, default=str))
