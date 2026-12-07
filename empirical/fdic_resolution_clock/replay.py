"""Audit FDIC terminal resolution labels without imputing a day-zero acquirer."""
import argparse
from collections import defaultdict
import csv
from datetime import date, datetime
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
SCHEMA = ("CERT", "FAILDATE", "FIN", "ID", "NAME", "QBFDEP", "RESTYPE", "RESTYPE1")
FAILURE_CODES = {"PA", "PI", "PO", "DINB"}
DIGITS = re.compile(r"[0-9]+", re.ASCII)


def verified(path, spec):
    dat = Path(path).read_bytes()
    if len(dat) != spec["bytes"] or hashlib.sha256(dat).hexdigest() != spec["sha256"]:
        raise ValueError(f"{path}: unpinned bytes")
    return dat


def integer(raw):
    if not DIGITS.fullmatch(raw):
        raise ValueError(f"expected a nonnegative printed integer, not {raw!r}")
    return int(raw)


def load_rows(raw):
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    if tuple(reader.fieldnames or ()) != SCHEMA:
        raise ValueError("unexpected BankFind source schema")
    seen = [set() for _ in range(3)]
    result = []
    for r in reader:
        if None in r or None in r.values() or not r["NAME"]:
            raise ValueError("malformed BankFind row")
        id_,cert,fin,weight = map(integer,(r["ID"],r["CERT"],r["FIN"],r["QBFDEP"]))
        d = datetime.strptime(r["FAILDATE"],"%m/%d/%Y").date()
        if not (2008 <= d.year <= 2025) or not id_ or not cert or id_ in seen[0]:
            raise ValueError("out-of-scope date or duplicate/empty ID")
        seen[0].add(id_)
        cls,code = r["RESTYPE"],r["RESTYPE1"]
        if cls == "FAILURE":
            if code not in FAILURE_CODES or not fin or fin in seen[1] or cert in seen[2]:
                raise ValueError("unrecognized failure code or duplicate/empty termination key")
            seen[1].add(fin)
            seen[2].add(cert)
        elif (cls,code) != ("ASSISTANCE","OBAM"):
            raise ValueError("unrecognized assistance partition")
        result.append(dict(id=id_,cert=cert,fin=fin,date=d,name=r["NAME"],
                           weight=weight,cls=cls,code=code))
    return result


def totals(rows):
    return [len(rows),sum(r["weight"] for r in rows)]


def ratio(n,d):
    return str(Fraction(n,d)) if d else None


def scope(rows, bridges):
    codes = defaultdict(list)
    for r in rows:
        codes[r["code"]].append(r)
    n,w = totals(rows)
    p,m = totals(codes["PA"])
    b,bw = totals([r for r in codes["PA"] if str(r["fin"]) in bridges])
    return dict(total=[n,w], by_code={k:totals(v) for k,v in codes.items() if v},
                pa_shares=[ratio(p,n),ratio(m,w)],
                known_bridge_pa=[b,bw], pa_same_day_possible_max=[p-b,m-bw],
                pa_same_day_share_upper=[ratio(p-b,p),ratio(m-bw,m)])


def report(raw, bridges):
    rows = load_rows(raw)
    failures = [r for r in rows if r["cls"] == "FAILURE"]
    by_fin = {str(r["fin"]):r for r in failures}
    if set(bridges) != {"10539","10540"}:
        raise ValueError("unexpected predesignated bridge FIN set")
    clocks = []
    for f,info in sorted(bridges.items()):
        r = by_fin.get(f)
        if not r or r["date"].year!=2023 or r["code"]!="PA":
            raise ValueError("bridge does not match scoped PA case")
        start = r["date"]
        b, a, end = map(date.fromisoformat,(info["bridge_agreement"],info["announced"],
                                           info["effective_private_agreement"]))
        if not start <= b <= a <= end or not start < end:
            raise ValueError("inconsistent bridge chronology")
        clocks.append(dict(fin=r["fin"],bankfind_id=r["id"],cert=r["cert"],name=r["name"],
                           code=r["code"],weight=r["weight"],failure_date=start.isoformat(),
                           bridge_agreement=b.isoformat(),announced=a.isoformat(),
                           effective_private_agreement=end.isoformat(),
                           days_failure_to_bridge=(b-start).days,
                           days_failure_to_private_agreement=(end-start).days,
                           days_bridge_to_private_agreement=(end-b).days))
    years = defaultdict(list)
    for r in failures:
        years[r["date"].year].append(r)
    return dict(source_rows=len(rows),
                excluded_assistance=dict(OBAM=totals([r for r in rows if r["cls"]=="ASSISTANCE"])),
                period=scope(failures,bridges), only_2023=scope(years[2023],bridges),
                without_2023=scope([r for r in failures if r["date"].year!=2023],bridges),
                annual={str(y):scope(years[y],bridges) for y in range(2008,2026)},
                bridge_clocks=clocks, deposit_unit="nominal USD thousands")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw",type=Path,default=HERE/"bankfind.csv")
    parser.add_argument("--definition",type=Path)
    parser.add_argument("--rule",type=Path)
    args = parser.parse_args()
    pins=json.loads((HERE/"sources.json").read_bytes())
    for name in ("definition","rule"):
        path=getattr(args,name)
        if path is not None:
            verified(path,pins[name])
    data=report(verified(args.raw,pins["csv"]),json.loads((HERE/"bridges.json").read_bytes()))
    print(json.dumps(data,indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
