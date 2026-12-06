"""Replay the formation-level Parcoursup 2025 issue-time margin benchmark."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
NUM = ("prop_tot", "acc_tot", "acc_debutpp", "acc_datebac", "acc_finpp", "acc_pp", "acc_pc")
LABELS = ("opening", "pre_bac", "pre_main_end")


def overlap(total, left, right):
    if not (0 <= left <= total and 0 <= right <= total):
        raise ValueError("intersection margins outside population")
    return [max(0, left+right-total), min(left, right)]


def rate(numerator, denominator):
    return str(Fraction(numerator, denominator)) if denominator else None


def read_rows(stream):
    reader = csv.DictReader(stream, delimiter=";")
    fields = reader.fieldnames or []
    needed = set(NUM) | {"select_form", "cod_aff_form", "session"}
    if not needed <= set(fields) or len(set(fields)) != len(fields):
        raise ValueError("invalid CSV fields")
    missing = dict.fromkeys(NUM, 0)
    keys, sessions = Counter(), Counter()
    groups = defaultdict(list)
    line_count = 0
    for line in reader:
        line_count += 1
        if None in line or None in line.values():
            raise ValueError(f"CSV shape mismatch at source row {line_count}")
        keys[line["cod_aff_form"]] += 1
        sessions[line["session"]] += 1
        blank = [k for k in NUM if not line[k].strip()]
        for k in blank:
            missing[k] += 1
        if blank:
            continue
        if any(re.fullmatch(r"[0-9]+", line[k]) is None for k in NUM):
            raise ValueError(f"invalid numeric field at source row {line_count}")
        p, a, op, bac, end, pp, pc = item = tuple(int(line[k]) for k in NUM)
        if not (0 <= op <= bac <= end <= a <= p and 0 <= pp and 0 <= pc and pp+pc <= a):
            raise ValueError(f"inconsistent source row {line_count}")
        group = line["select_form"] or "(missing)"
        if group == "all":
            raise ValueError("conflicting reserved group label")
        groups[group].append(item)
        groups["all"].append(item)
    included = len(groups["all"])
    if line_count == 0:
        raise ValueError("empty CSV")
    profile = dict(columns=len(fields), rows=line_count, included=included,
                   skipped=line_count-included, missing=missing, blank_keys=keys[""],
                   duplicate_keys=sum(n-1 for k, n in keys.items() if k), sessions=dict(sessions))
    return profile, dict(groups)


def summary(rows):
    p, a, op, bac, end, pp, pc = (sum(row[i] for row in rows) for i in range(len(NUM)))

    def moment(early):
        bounds = [early, early+(p-a)]
        return dict(accepted_origin=early, among_accepted=rate(early, a),
                    all_offer_count=bounds, among_all_offers=[rate(k, p) for k in bounds])

    def aggregate_pairs(pairs, pooled):
        bounds = [overlap(*x) for x in pairs]
        return dict(per_formation=[sum(b[i] for b in bounds) for i in range(2)],
                    pooled=overlap(*pooled))

    return dict(rows=len(rows), zero_offers=sum(x[0] == 0 for x in rows),
                zero_accepts=sum(x[1] == 0 for x in rows),
                phase_residual_rows=sum(x[1] != x[5]+x[6] for x in rows),
                phase_residual=a-pp-pc, offers=p, acceptances=a, pp=pp, pc=pc,
                bins=[op, bac-op, end-bac, a-end],
                cutoffs={k: moment(v) for k, v in zip(LABELS, (op, bac, end))},
                pc_early=aggregate_pairs(((x[1],x[6],x[4]) for x in rows), (a,pc,end)),
                pp_late=aggregate_pairs(((x[1],x[5],x[1]-x[4]) for x in rows), (a,pp,a-end)))


def pinned(source_dir):
    records = json.loads((HERE/"sources.json").read_text())
    for name, row in records.items():
        data = (source_dir/row["file"]).read_bytes()
        if len(data) != row["bytes"] or hashlib.sha256(data).hexdigest() != row["sha256"]:
            raise ValueError(f"raw source mismatch for {name}")
        yield name, row["sha256"], data


def build_report(source_dir):
    hashes = {}
    for name, digest, data in pinned(source_dir):
        hashes[name] = digest
        if name == "csv":
            with io.TextIOWrapper(io.BytesIO(data), encoding="utf-8-sig", newline="") as stream:
                profile, groups = read_rows(stream)
    if profile["sessions"] != {"2025": profile["rows"]}:
        raise ValueError("wrong campaign session")
    return dict(schema="institutional-lab/parcoursup-offer-clock/v1", profile=profile,
                groups={group: summary(rows) for group, rows in groups.items()}, sources=hashes)


def _main():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("--sources", type=Path, required=True)
    cli.add_argument("--output", type=Path)
    args = cli.parse_args()
    rendered = json.dumps(build_report(args.sources), indent=2, sort_keys=True,
                          ensure_ascii=False) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    _main()
