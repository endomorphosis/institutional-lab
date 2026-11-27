"""Reconcile comparison rows and distinct card keys in two public exports."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path


FIELDS = (
    "county_name", "contest_name", "imprinted_id", "ballot_type",
    "choice_per_voting_computer", "audit_board_selection", "consensus",
    "record_type", "audit_board_comment", "timestamp", "cvr_id", "audit_reason",
)
PINNED_SHA256 = (
    "8ad8b93e747cb2368465cd47665772a6c89057bdad85aeb94bf173d9133c1559",
    "edb71736deab1065fa1975dc2a7df59413f68ae3375cc894670752717d6b106c",
)


def read_export(path, expected_sha=None):
    """Key by county, imprinted card ID and displayed contest name."""
    path = Path(path)
    with path.open("rb") as f:
        digest = hashlib.sha256()
        while block := f.read(1 << 20):
            digest.update(block)
    actual_sha = digest.hexdigest()
    if expected_sha is not None and actual_sha != expected_sha:
        raise ValueError("source digest differs from the pinned snapshot")

    rows, identifiers = {}, {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        if tuple(next(reader, ())) != FIELDS:
            raise ValueError("unexpected comparison schema")
        for row in reader:
            if len(row) != len(FIELDS):
                raise ValueError("wrong number of comparison fields")
            county, contest, imprint = row[:3]
            cvr = row[10]
            if not all(s.strip() for s in (county, contest, imprint, cvr)):
                raise ValueError("missing card, CVR or contest identifier")
            card = (county, imprint)
            if identifiers.setdefault(card, cvr) != cvr:
                raise ValueError("a card key maps to more than one CVR within snapshot")
            key = (*card, contest)
            if key in rows:
                raise ValueError("nonunique card-contest key")
            rows[key] = tuple(row)
    if not rows:
        raise ValueError("empty comparison snapshot")
    return rows, actual_sha


def summarize(rows):
    multiplicity = Counter(k[:2] for k in rows)
    return {
        "comparison_rows": len(rows),
        "distinct_county_card_keys": len(multiplicity),
        "extra_contest_rows_beyond_one_per_card": len(rows) - len(multiplicity),
        "counties_in_export": len({k[0] for k in multiplicity}),
        "cards_by_number_of_comparison_rows": dict(sorted(Counter(multiplicity.values()).items())),
    }


def reconcile(first, second, *, expected_sha256=None):
    p1, p2 = expected_sha256 if expected_sha256 is not None else (None, None)
    rows1, sha1 = read_export(first, p1)
    rows2, sha2 = read_export(second, p2)
    keys1, keys2 = rows1.keys(), rows2.keys()
    retained = keys1 & keys2
    added = keys2 - keys1
    cards1, cards2 = ({k[:2] for k in rows} for rows in (rows1, rows2))
    changed = sum(rows1[k] != rows2[k] for k in retained)
    dropped = len(keys1 - keys2)
    return {
        "scope": "Counts of rows and distinct card keys in pinned reports; not an audit outcome or risk computation.",
        "round_1": {"sha256": sha1, **summarize(rows1)},
        "round_2": {"sha256": sha2, **summarize(rows2)},
        "round_1_to_round_2": {
            "retained_keys": len(retained),
            "retained_rows_with_changed_fields": changed,
            "new_comparison_keys": len(added),
            "dropped_comparison_keys": dropped,
            "new_card_keys": len(cards2 - cards1),
            "dropped_card_keys": len(cards1 - cards2),
            "new_rows_on_previously_seen_card_keys": sum(k[:2] in cards1 for k in added),
            "round_2_contains_all_round_1_rows_unchanged": not (changed or dropped),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("round_1")
    parser.add_argument("round_2")
    args = parser.parse_args()
    print(json.dumps(reconcile(args.round_1, args.round_2, expected_sha256=PINNED_SHA256),
                     indent=2, sort_keys=True))
