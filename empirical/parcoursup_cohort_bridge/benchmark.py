"""Audit whether published same-label offers can contain final acceptances."""
from argparse import ArgumentParser
import csv
import io
import json
from pathlib import Path
import re

from empirical.parcoursup_offer_clock.benchmark import pinned


OFFER_CLASS = ("prop_tot_bg", "prop_tot_bt", "prop_tot_bp", "prop_tot_at")
OFFER_AID = ("prop_tot_bg_brs", "prop_tot_bt_brs", "prop_tot_bp_brs")
ACCEPT_CLASS = ("acc_bg", "acc_bt", "acc_bp", "acc_at")
FIELDS = ("prop_tot", "acc_tot", "acc_brs", "acc_neobac", *OFFER_CLASS,
          *OFFER_AID, *ACCEPT_CLASS)
LABELS = {
    "aid": ["aid", "other_terminal_or_new", "other"],
    "qualification": ["general", "technological", "vocational", "other"],
}


def read_rows(stream):
    reader = csv.DictReader(stream, delimiter=";")
    fields = reader.fieldnames or []
    if not set((*FIELDS, "cod_aff_form", "session")) <= set(fields):
        raise ValueError("missing required CSV fields")
    if len(set(fields)) != len(fields):
        raise ValueError("duplicate CSV fields")
    groups = {name: [] for name in LABELS}
    seen = set()
    for i, row in enumerate(reader, 2):
        if None in row or None in row.values() or row["session"] != "2025":
            raise ValueError(f"bad row shape or campaign at row {i}")
        k = row["cod_aff_form"].strip()
        if not k or k in seen:
            raise ValueError(f"blank or duplicate formation key at row {i}")
        seen.add(k)
        if any(re.fullmatch(r"[0-9]+(?:\.0+)?" if col in (*OFFER_CLASS,*OFFER_AID)
                            else r"[0-9]+", row[col]) is None for col in FIELDS):
            raise ValueError(f"missing or invalid numeric field at row {i}")
        counts = {col: int(row[col].partition(".")[0]) for col in FIELDS}
        offers = [counts[c] for c in OFFER_CLASS]
        aid = [counts[c] for c in OFFER_AID]
        final = [counts[c] for c in ACCEPT_CLASS]
        b, neo = counts["acc_brs"], counts["acc_neobac"]
        if not (counts["acc_tot"] <= counts["prop_tot"] and
                sum(offers) == counts["prop_tot"] and
                sum(final) == counts["acc_tot"] and sum(final[:3]) == neo and
                b <= neo and all(x <= y for x,y in zip(aid,offers))):
            raise ValueError(f"inconsistent published partitions at row {i}")
        groups["aid"].append((k,[sum(aid),sum(offers[:3])-sum(aid),offers[3]],
                              [b,neo-b,final[3]]))
        groups["qualification"].append((k,offers,final))
    if not seen:
        raise ValueError("empty CSV")
    return dict(rows=len(seen),columns=len(fields)), groups


def reconcile(offers, accepted):
    """Match as many labels exactly as possible, then assign residual demand."""
    if len(offers) != len(accepted) or not offers or min(*offers,*accepted) < 0:
        raise ValueError("bad margin shapes or negative counts")
    if sum(offers) < sum(accepted):
        raise ValueError("acceptances exceed offer capacity")
    n = len(offers)
    w = [[0]*n for _ in range(n)]
    free,need = [],[]
    for i,(o,d) in enumerate(zip(offers,accepted)):
        m = min(o,d)
        w[i][i] = m
        free.append(o-m)
        need.append(d-m)
    for i in range(n):
        for j in range(n):
            x = min(free[i],need[j])
            w[i][j] += x
            free[i] -= x
            need[j] -= x
    return w,free


def summarize(rows, labels):
    n = len(labels)
    offers, accepted, deficits, positive, zero, unused = ([0]*n for _ in range(6))
    witness = [[0]*n for _ in range(n)]
    deficit_rows = 0
    example = None
    for key,o,a in rows:
        matrix, free = reconcile(o,a)
        delta = [max(0,d-p) for p,d in zip(o,a)]
        minimum = sum(delta)
        deficit_rows += bool(minimum)
        if minimum and (example is None or
                        (-minimum,key) < (-example["minimum"],example["id"])):
            example = dict(id=key, offers=o, accepted=a, minimum=minimum,
                           witness=matrix, unused=free)
        for i in range(n):
            offers[i] += o[i]
            accepted[i] += a[i]
            deficits[i] += delta[i]
            positive[i] += bool(delta[i] and o[i])
            zero[i] += bool(delta[i] and not o[i])
            unused[i] += free[i]
            for j in range(n):
                witness[i][j] += matrix[i][j]
    return dict(labels=labels, offers=offers, accepted=accepted,
                formation_deficit=deficits,
                pooled_deficit=[max(0,a-o) for a,o in zip(accepted,offers)],
                deficit_rows=deficit_rows, positive_offer_cells=positive,
                zero_offer_cells=zero, witness=witness, unused=unused, example=example)


def build_report(source_dir):
    hashes = {}
    for name,digest,data in pinned(source_dir):
        hashes[name] = digest
        if name == "csv":
            with io.TextIOWrapper(io.BytesIO(data),encoding="utf-8-sig",newline="") as stream:
                profile,groups = read_rows(stream)
    return dict(schema="institutional-lab/parcoursup-cohort-bridge/v1",profile=profile,
                sources=hashes,groups={g:summarize(rows,LABELS[g]) for g,rows in groups.items()})


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    p = parser.parse_args()
    rendered = json.dumps(build_report(p.sources),indent=2,sort_keys=True)+"\n"
    if p.output is None:
        print(rendered,end="")
    else:
        p.output.write_text(rendered,encoding="utf-8")


if __name__ == "__main__":
    main()
