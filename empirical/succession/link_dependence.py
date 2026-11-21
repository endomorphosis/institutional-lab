"""Audit repeated person-pair signatures without asserting identity linkage."""

import argparse
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path

from .link_screen import load
from .ruler_records import TAB_SHA256, _int

ROOT = Path(__file__).resolve().parents[2] / "validation" / "succession_link_dependence"


def signature(row_from, row_to):
    def identity(r):
        name = " ".join(r["name"].casefold().split())
        born = r["birth"]
        return (name, _int(born)) if name and born not in ("", ".") else None
    pair = identity(row_from), identity(row_to)
    return (*pair, _int(row_from["year"])) if all(pair) else None


def evaluate(archive, screens):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != TAB_SHA256:
        raise ValueError("archival TSV SHA-256 mismatch")
    starts, ends = {}, {}
    with archive.open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            key = tuple(_int(r[k]) for k in ("id_country", "id_reign"))
            for keep, table in (((_int(r["year"]) == _int(r["ascension"])), starts),
                                (bool(_int(r["reign_end"])), ends)):
                if keep:
                    if key in table:
                        raise ValueError("duplicate archival boundary")
                    table[key] = r
    grouped = defaultdict(list)
    id_pairs = set()
    for row in screens:
        if row["matches_unique_oldest_18_and_both_kin"] != "1":
            continue
        p, a, b, label = (int(row[k]) for k in ("polity", "former_reign", "next_reign", "terminal_label"))
        former, successor = ends[p, a], starts[p, b]
        id_pairs.add((_int(former["id_monarch"]), _int(successor["id_monarch"])))
        # Missing proxy coordinates do not force a match with another record.
        sig = signature(former, successor)
        grouped[sig if sig is not None else (p, a, b)].append((p, a, b, label))
    groups = tuple(sorted(sorted(cell) for cell in grouped.values()))
    repeated = tuple(g for g in groups if len(g) > 1)
    labels = lambda cell: {row[-1] for row in cell}
    return dict(rows=sum(map(len, groups)), archival_id_pairs=len(id_pairs),
                distinct_exact_signatures_or_unknown_singletons=len(groups),
                groups_with_multiple_rows=len(repeated),
                rows_in_repeated_groups=sum(map(len, repeated)),
                label_patterns={"only_0":sum(labels(s) == {0} for s in groups),
                                "only_1":sum(labels(s) == {1} for s in groups),
                                "mixed":sum(labels(s) == {0, 1} for s in groups)},
                repeated_reign_links=[dict(terminal_year=_int(ends[g[0][:2]]["year"]),
                                          links=g, mixed_labels=(len(labels(g)) > 1)) for g in repeated])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_tsv", type=Path)
    print(json.dumps(evaluate(p.parse_args().source_tsv, load()), indent=2, sort_keys=True))
