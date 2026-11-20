"""Auditable projection of the 2021 kinship panel, not the 2014 Table 1 sample."""

import argparse
import csv
from dataclasses import dataclass, fields
from decimal import Decimal
from fractions import Fraction
import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2] / "validation" / "succession_ruler_records"
SOURCE = "https://doi.org/10.7910/DVN/M2E5OI"
TAB_SHA256 = "23b5740558bba45c50af20e99f38343451d8ed4dcc965c6cfefce7b9af14b4d7"
START, CUTOFF = 1000, 1799


@dataclass(frozen=True)
class Record:
    polity: int
    reign: int
    ruler: int
    first: int
    last: int
    accession: int
    printed_end: int
    terminal_observed: int
    initial_primogeniture: int
    final_primogeniture: int
    primogeniture_changed: int
    authors_deposition: int
    dow_deposition: int


def _int(value):
    x = Decimal(value)
    if not x.is_finite() or x != x.to_integral_value():
        raise ValueError("non-integral source value")
    return int(x)


def _validate(bit):
    if bit not in (0, 1):
        raise ValueError("expected binary source field")
    return bit


def read_source(path):
    """Regenerate the small empirical extract from version-pinned archival TSV."""
    if hashlib.sha256(path.read_bytes()).hexdigest() != TAB_SHA256:
        raise ValueError("archival TSV SHA-256 does not match the documented download")
    groups = {}
    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file, delimiter="\t"):
            key = _int(row["id_country"]), _int(row["id_reign"])
            fields_to_keep = ["year", "id_monarch", "ascension", "descension",
                              "dum_interregnum", "reign_end", "primogeniture",
                              "deposed_our", "deposed_dow"]
            groups.setdefault(key, []).append(tuple(_int(row[f]) for f in fields_to_keep))
    result = []
    blank = 0
    for (polity, reign), observations in sorted(groups.items()):
        observations.sort()
        y, ids, a, d, vacancy, end, prim, own, dow = map(tuple, zip(*observations))
        if any(len(set(values)) != 1 for values in (ids, a, d, vacancy)):
            raise ValueError("inconsistent identity, dating or interregnum within a reign")
        if _validate(vacancy[0]):
            blank += 1
            if any(own) or any(dow):
                raise ValueError("deposition coded for an empty office")
            continue
        if (y != tuple(range(y[0], y[-1] + 1)) or
                not START <= y[0] <= y[-1] <= CUTOFF or
                not a[0] <= y[0] <= y[-1] <= d[0]):
            raise ValueError("noncontiguous or inconsistent observed years")
        for value in (*end, *prim, *own, *dow):
            _validate(value)
        if (any(end[:-1]) or end[-1] != int(y[-1] == d[0]) or
                any((o or w) and not e for o, w, e in zip(own, dow, end))):
            raise ValueError("outcome flags do not match the terminal row")
        result.append(Record(polity, reign, ids[0], y[0], y[-1], a[0], d[0], end[-1],
                             prim[0], prim[-1], int(len(set(prim)) > 1), own[-1], dow[-1]))
    if blank != 18:
        raise ValueError("interregnum count differs from pinned source")
    return tuple(result)


def write_extract(records, file):
    writer = csv.writer(file, lineterminator="\n")
    names = [f.name for f in fields(Record)]
    writer.writerow(names)
    for record in records:
        writer.writerow([getattr(record, key) for key in names])


def load_extract(path=ROOT / "reigns.csv"):
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != [f.name for f in fields(Record)]:
            raise ValueError("unexpected extract schema")
        return tuple(Record(**{k: int(v) for k, v in row.items()}) for row in reader)


def counts(records, coding, bins):
    """Finite-cohort bounds for deposition by an inclusive calendar-year bin."""
    if coding not in ("authors_deposition", "dow_deposition"):
        raise ValueError("unknown coding")
    if type(bins) is not int or bins < 1 or not records:
        raise ValueError("positive horizon and nonempty cohort required")
    if any(r.first != r.accession for r in records):
        raise ValueError("accession cohort requires observation from accession")
    observed = unknown = 0
    for row in records:
        span = row.last - row.accession + 1
        observed += bool(getattr(row, coding) and span <= bins)
        unknown += bool(not row.terminal_observed and span < bins)
    n = len(records)
    return {"n": n, "events": observed, "unresolved_before_horizon": unknown,
            "bounds": [Fraction(observed, n), Fraction(observed + unknown, n)]}


def evaluate(records):
    tally = lambda pred: sum(bool(pred(row)) for row in records)
    cohort = tuple(r for r in records if r.first == r.accession)
    by_regime = {"source_label_0_at_accession": tuple(r for r in cohort if not r.initial_primogeniture),
                 "source_label_1_at_accession": tuple(r for r in cohort if r.initial_primogeniture)}
    outcome = {
        label: {str(k): {coding: counts(rows, coding, k)
                         for coding in ("authors_deposition", "dow_deposition")}
                for k in (1, 5, 10)}
        for label, rows in by_regime.items()
    }
    return {
        "source": SOURCE,
        "reign_records": len(records),
        "polities": len({r.polity for r in records}),
        "interregna_not_reigns": 18,
        "late_entry_excluded_from_accession_cohort": len(records) - len(cohort),
        "terminal_row_not_observed": tally(lambda r: not r.terminal_observed),
        "cutoff_censored_1799": tally(lambda r: not r.terminal_observed and r.last == CUTOFF),
        "earlier_end_of_coverage": tally(lambda r: not r.terminal_observed and r.last < CUTOFF),
        "same_calendar_year_complete": tally(lambda r: r.terminal_observed and r.accession == r.last),
        "primogeniture_changes_within_observed_reign": tally(lambda r: r.primogeniture_changed),
        "terminal_coding_overlap": {
            "both": tally(lambda r: r.authors_deposition and r.dow_deposition),
            "authors_only": tally(lambda r: r.authors_deposition and not r.dow_deposition),
            "dow_only": tally(lambda r: r.dow_deposition and not r.authors_deposition),
        },
        "by_inclusive_calendar_year_bin": outcome,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-tsv", type=Path)
    parser.add_argument("--write-extract", action="store_true")
    args = parser.parse_args()
    if args.write_extract and not args.source_tsv:
        parser.error("--write-extract requires a verified --source-tsv")
    records = read_source(args.source_tsv) if args.source_tsv else load_extract()
    if args.write_extract:
        import sys
        write_extract(records, sys.stdout)
    else:
        print(json.dumps(evaluate(records), indent=2, sort_keys=True, default=str))
