"""Sharp group timing bounds from published Parcoursup acceptance margins."""
from argparse import ArgumentParser
import csv
from collections import Counter
from fractions import Fraction
import io
import json
from pathlib import Path
import re

from empirical.parcoursup_offer_clock.benchmark import LABELS, pinned


NUM = ("acc_brs", "acc_neobac", "acc_tot", "acc_debutpp", "acc_datebac", "acc_finpp")
KEY = "cod_aff_form"


def read_rows(stream):
    reader = csv.DictReader(stream, delimiter=";")
    fields = reader.fieldnames or []
    if not set((*NUM, KEY, "session")) <= set(fields) or len(set(fields)) != len(fields):
        raise ValueError("invalid CSV fields")
    rows, seen = [], set()
    for i, row in enumerate(reader, 2):
        if None in row or None in row.values() or row["session"] != "2025":
            raise ValueError(f"bad row shape or campaign at row {i}")
        k = row[KEY].strip()
        if not k or k in seen:
            raise ValueError(f"blank or duplicate formation key at row {i}")
        seen.add(k)
        if any(re.fullmatch(r"[0-9]+", row[col]) is None for col in NUM):
            raise ValueError(f"missing or invalid numeric field at row {i}")
        b, neo, acc, op, bac, end = (int(row[col]) for col in NUM)
        if not (b <= neo <= acc and op <= bac <= end <= acc):
            raise ValueError(f"inconsistent groups or cutoffs at row {i}")
        rows.append(((b, neo-b, acc-neo), (op, bac, end)))
    if not rows:
        raise ValueError("empty CSV")
    return len(fields), rows


def fill(groups, early, order):
    """Integer prefix of one fixed order of the three capacity blocks."""
    result = [0, 0, 0]
    for g in order:
        match = min(groups[g], early)
        result[g] = match
        early -= match
    return result


def witnesses(groups, early):
    return fill(groups, early, (1, 2, 0)), fill(groups, early, (0, 2, 1))


def contrast(groups, allocations):
    b, n, _ = groups
    return Fraction(allocations[0], b) - Fraction(allocations[1], n)


def side(groups, low, high):
    if not groups[0] or not groups[1]:
        return "unsupported"
    lo, hi = contrast(groups, low), contrast(groups, high)
    if lo > 0:
        return "positive"
    if hi < 0:
        return "negative"
    if lo == hi == 0:
        return "zero"
    return "includes_zero"


def totals(vectors):
    return [sum(col) for col in zip(*vectors)]


def bounds(groups, low, high):
    return dict(lower=low, upper=high,
                gap=[str(contrast(groups, x)) for x in (low, high)]
                if groups[0] and groups[1] else [None, None])


def summarize(columns, rows):
    groups = totals(group for group, _ in rows)
    cuts = {}
    for j, label in enumerate(LABELS):
        low, high = [0, 0, 0], [0, 0, 0]
        signs = Counter(dict.fromkeys(("positive", "negative", "zero",
                                       "includes_zero", "unsupported"), 0))
        early = 0
        for g, cutoff in rows:
            small, large = witnesses(g, cutoff[j])
            for i in range(3):
                low[i] += small[i]
                high[i] += large[i]
            signs[side(g, small, large)] += 1
            early += cutoff[j]
        cuts[label] = dict(early=early, formation=bounds(groups, low, high),
                           pooled=bounds(groups, *witnesses(groups, early)),
                           formation_signs=dict(signs))
    return dict(profile=dict(rows=len(rows), columns=columns, groups=groups), cutoffs=cuts)


def build_report(source_dir):
    hashes = {}
    for name, digest, data in pinned(source_dir):
        hashes[name] = digest
        if name == "csv":
            with io.TextIOWrapper(io.BytesIO(data), encoding="utf-8-sig", newline="") as stream:
                result = summarize(*read_rows(stream))
    return dict(schema="institutional-lab/parcoursup-aid-timing/v1", sources=hashes, **result)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rendered = json.dumps(build_report(args.sources), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
