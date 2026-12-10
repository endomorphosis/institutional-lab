"""Reconcile certified California LCFF snapshots, not payments or resident moves."""
from __future__ import annotations

import argparse
from collections import Counter
import csv
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from hashlib import sha256
import io
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile

BASE = Path("validation/lcff_aid_vintages")
P12 = ("P-1", "P-2")
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
HEADERS = {
    "A":"County Code", "B":"District Code", "C":"School Code", "D":"Local Educational Agency",
    "E":"Charter Number", "F":"Funded Grades TK/K-3 ADA", "G":"Funded Grades 4-6 ADA",
    "H":"Funded Grades 7-8 ADA", "I":"Funded  Grades 9-12 ADA",
    "J":"Total Funded ADA or Alternative Education Grant ADA",
    "P":"Total LCFF Entitlement", "Q":"Total Local Revenue or In-Lieu of Property Taxes",
    "R":"Education Protection Account Entitlement", "S":"Net State Aid", "T":"Additional SA for MSA Guarantee",
}
FIELDS = ("cds","sheet_row","name","ada100","entitlement","local","epa","net","msa")


@dataclass(frozen=True)
class District:
    cds: str
    sheet_row: int
    name: str
    ada100: int
    entitlement: int
    local: int
    epa: int
    net: int
    msa: int

    @property
    def before_floor(self):
        return self.entitlement - self.local - self.epa

    @property
    def residual(self):
        return self.net - max(0, self.before_floor)

    def cells(self):
        return tuple(getattr(self, f) for f in FIELDS)


def exact_unit(raw: str, scale: int = 1) -> int:
    if not raw:
        raise ValueError("missing numeric cell")
    try:
        x = Decimal(raw)*scale
    except InvalidOperation as e:
        raise ValueError("not a numeric cell") from e
    if not x.is_finite() or x < 0:
        raise ValueError("nonfinite or negative cell")
    n = x.to_integral_value()
    # Ignore only binary representation fuzz in published hundredth ADA.
    if abs(x-n) > (Decimal("0.00001") if scale == 100 else 0):
        raise ValueError(f"value is not on the expected scale: {raw}")
    return int(n)


def parse_workbook(path: Path, source: dict) -> tuple[dict, dict]:
    payload = path.read_bytes()
    if len(payload) != source["workbook_bytes"] or sha256(payload).hexdigest() != source["workbook_sha256"]:
        raise ValueError("not the pinned 2025-26 LCFF workbook bytes")
    all_rows, cover = {}, {}
    with ZipFile(io.BytesIO(payload)) as z:
        shared = ["".join(t.text or "" for t in s.iter(NS+"t"))
                  for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {r.attrib["Id"]: r.attrib["Target"]
                for r in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        sheets = {s.attrib["name"]: rels[s.attrib[REL+"id"]]
                  for s in wb.find(NS+"sheets")}
        for cycle, sheet in zip(P12, source["sheet_names"], strict=True):
            target = sheets[sheet]
            if not re.fullmatch(r"worksheets/sheet[0-9]+\.xml", target):
                raise ValueError("not a local numeric worksheet part")
            root = ET.fromstring(z.read("xl/"+target))
            cs = Counter({"lea_rows":0,"district_coded_noncharter":0,"without_four_grades":0,"without_target_values":0})
            table, seen, headers = {}, set(), False
            for row in root.find(NS+"sheetData"):
                idx = int(row.attrib["r"])
                if idx < 5:
                    continue
                values = {}
                for c in row:
                    col = c.attrib["r"].rstrip("0123456789")
                    if col not in HEADERS:
                        continue
                    v = c.findtext(NS+"v", default="")
                    if c.get("t") == "s":
                        v = shared[int(v)]
                    elif c.get("t") == "inlineStr":
                        v = "".join(t.text or "" for t in c.iter(NS+"t"))
                    values[col] = v.strip()
                if idx == 5:
                    if any(values.get(k,"").split() != v.split() for k,v in HEADERS.items()):
                        raise ValueError("pinned column structure changed")
                    headers = True
                    continue
                county,district,school = (values.get(k,"") for k in "ABC")
                if not county.isdigit():
                    continue
                if not (district.isdigit() and school.isdigit()):
                    raise ValueError(f"unreadable LEA key on {cycle}:{idx}")
                cs["lea_rows"] += 1
                if school.zfill(7) != "0000000" or values.get("E") != "N/A":
                    continue
                cs["district_coded_noncharter"] += 1
                cds = county.zfill(2)+district.zfill(5)+school.zfill(7)
                if cds in seen or len(cds)!=14:
                    raise ValueError(f"duplicate or malformed district key {cds}")
                seen.add(cds)
                grades = [values.get(k,"") for k in "FGHI"]
                if any(v in {"", "N/A"} for v in grades):
                    cs["without_four_grades"] += 1
                    continue
                _ = [exact_unit(v,100) for v in grades]
                vals = [values.get(k,"") for k in "JPQRST"]
                if any(v in {"", "N/A"} for v in vals):
                    cs["without_target_values"] += 1
                    continue
                ada,*dollars = [exact_unit(v,100 if i == 0 else 1) for i,v in enumerate(vals)]
                table[cds] = District(cds,idx,values["D"],ada,*dollars)
            if not headers or not table:
                raise ValueError(f"empty or invalid sheet for {cycle}")
            cs["retained"] = len(table)
            all_rows[cycle],cover[cycle] = dict(sorted(table.items())),dict(cs)
    return all_rows,cover


def csv_rows(rows: dict[str, District]) -> str:
    out = io.StringIO(newline="")
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(FIELDS)
    writer.writerows(r.cells() for r in sorted(rows.values(),key=lambda d:d.cds))
    return out.getvalue()


def read_csv(path: Path) -> dict[str, District]:
    with path.open(newline="") as src:
        reader = csv.reader(src)
        if tuple(next(reader)) != FIELDS:
            raise ValueError("offline projection header changed")
        rows = {}
        for cds,ix,name,*vals in reader:
            if not re.fullmatch(r"[0-9]{7}0000000", cds) or cds in rows or not name or int(ix)<6:
                raise ValueError(f"invalid or duplicate row {cds}")
            rows[cds] = District(cds,int(ix),name,*(exact_unit(v) for v in vals))
        return rows


def label(x: int) -> str:
    return "up" if x > 0 else "down" if x < 0 else "same"


def report(rows: dict, coverage: dict) -> dict:
    p1,p2=(rows[key] for key in P12)
    matched = sorted(p1.keys() & p2.keys())
    if not matched:
        raise ValueError("no matched complete districts")
    out = {"coverage": coverage, "matched": len(matched), "only": {
        "P-1": sorted(p1.keys()-p2.keys()), "P-2": sorted(p2.keys()-p1.keys())}}
    all_signs = [f"{a}/{s}" for a in ("up","down","same") for s in ("up","down","same")]
    ada_net = dict.fromkeys(all_signs,0)
    ent_net = dict.fromkeys(all_signs,0)
    examples, residual_rows, names = [], [], []
    floor = dict.fromkeys(P12,0)
    counts = dict(ada_up_entitlement_up_net_down=0, certified_msa_changed=0)
    for k in matched:
        a,b=p1[k],p2[k]
        if a.name != b.name:
            names.append((k,a.name,b.name))
        for c,r in zip(P12, (a,b), strict=True):
            floor[c] += r.before_floor < 0
            if r.residual:
                residual_rows.append(dict(cycle=c,cds=k,state_aid_residual=r.residual))
        da,de,ds=b.ada100-a.ada100,b.entitlement-a.entitlement,b.net-a.net
        ada_net[f"{label(da)}/{label(ds)}"] += 1
        ent_net[f"{label(de)}/{label(ds)}"] += 1
        counts["certified_msa_changed"] += a.msa != b.msa
        if da > 0 and de > 0 and ds < 0:
            counts["ada_up_entitlement_up_net_down"] += 1
            examples.append((ds,k))
    out.update(ada_net=ada_net,entitlement_net=ent_net,counts=counts,
               floor_strictly_binding=floor,residual_rows=residual_rows,name_changes=names)
    if examples:
        _,k=min(examples)
        a,b=p1[k],p2[k]
        changes={field:getattr(b,field)-getattr(a,field) for field in FIELDS[3:]}
        changes["floor_lift"]=max(0,-b.before_floor)-max(0,-a.before_floor)
        changes["reconciliation_residual"]=b.residual-a.residual
        out["worked_case"]=dict(cds=k,name=b.name,p1_row=a.sheet_row,p2_row=b.sheet_row,changes=changes,
                                p1=dict(zip(FIELDS[3:],a.cells()[3:],strict=True)),
                                p2=dict(zip(FIELDS[3:],b.cells()[3:],strict=True)))
    return out


def json_text(x: dict) -> str:
    return json.dumps(x,indent=2,sort_keys=True)+"\n"


def main() -> None:
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,default=BASE)
    p.add_argument("--workbook",type=Path)
    p.add_argument("--output",type=Path)
    args=p.parse_args()
    base=args.data
    rows={c:read_csv(base/(c+".csv")) for c in P12}
    coverage=json.loads((base/"coverage.json").read_text())
    for c in P12:
        if len(rows[c]) != coverage[c]["retained"]:
            raise ValueError(f"coverage and data disagree at {c}")
    if args.workbook:
        pinned,cc=parse_workbook(args.workbook,json.loads((base/"source.json").read_text()))
        if cc!=coverage or any(csv_rows(pinned[c]).encode() != (base/(c+".csv")).read_bytes() for c in P12):
            raise ValueError("workbook projection or coverage changed")
    result=json_text(report(rows,coverage))
    if args.output:
        args.output.write_text(result)
    else:
        print(result,end="")


if __name__ == "__main__":
    main()
