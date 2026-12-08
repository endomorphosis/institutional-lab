"""Exact description of MSPB appeal shares under matched case-type weights."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
DATA=HERE/"cases.json"
REPORT=HERE/"report.json"
YEARS=("2024","2025")
OUTCOMES=("dismissed","settled","adjudicated")
KEYS=("adverse","probation","rif","performance","aloc","suitability","csrs_legal",
      "csrs_disability","csrs_overpayment","fers_legal","fers_disability","fers_overpayment",
      "fercca","ira","userra","veoa","other")
SCOPES={"all":set(),"no_other":{"other"},"no_probation":{"probation"},
        "neither":{"other","probation"}}


def validate(fixture):
    rows=fixture["rows"]
    if tuple(r["key"] for r in rows)!=KEYS or set(fixture["totals"])!=set(YEARS):
        raise ValueError("unexpected published labels or order")
    for year in YEARS:
        for r in rows:
            vals=r[year]
            if (len(vals)!=4 or any(type(x) is not int or x<0 for x in vals)
                    or vals[0]==0 or vals[0]!=sum(vals[1:])):
                raise ValueError("invalid or nonclosing case count")
        sums=[sum(r[year][i] for r in rows) for i in range(4)]
        if sums!=fixture["totals"][year]:
            raise ValueError("sum does not match the published total")
    return rows


def summarize(rows, excluded):
    subset=[r for r in rows if r["key"] not in excluded]
    n,m=(sum(r[y][0] for r in subset) for y in YEARS)
    results={}
    for i, outcome in enumerate(OUTCOMES,1):
        cs={k:F(0) for k in ("24w24r","25w24r","24w25r","25w25r")}
        per=[]
        for row in subset:
            a,b=row["2024"],row["2025"]
            u,v=F(a[0],n),F(b[0],m)
            x,y=F(a[i],a[0]),F(b[i],b[0])
            for k,term in zip(cs,(u*x,v*x,u*y,v*y),strict=True):
                cs[k]+=term
            per.append(dict(key=row["key"],mix=(v-u)*(x+y)/2,within=(u+v)*(y-x)/2))
        mix=sum(r["mix"] for r in per)
        within=sum(r["within"] for r in per)
        change=cs["25w25r"]-cs["24w24r"]
        assert change==mix+within
        results[outcome]=dict(corners=cs,change=change,mix=mix,within=within,components=per)
    assert all(sum(r["corners"][c] for r in results.values())==1 for c in cs)
    return dict(n24=n,n25=m,outcomes=results)


def replay(path=DATA, fy24=None, fy25=None):
    if (fy24 is None)!=(fy25 is None):
        raise ValueError("supply both official PDFs or neither")
    fixture=json.loads(Path(path).read_bytes())
    for y,p in zip(YEARS,(fy24,fy25),strict=True):
        if p is not None and sha256(Path(p).read_bytes()).hexdigest()!=fixture["sources"][y]["sha256"]:
            raise ValueError(f"{y} PDF SHA256 mismatch")
    rows=validate(fixture)
    return dict(scopes={k:summarize(rows,v) for k,v in SCOPES.items()})


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--fy24",type=Path)
    cli.add_argument("--fy25",type=Path)
    args=cli.parse_args()
    print(json.dumps(replay(fy24=args.fy24,fy25=args.fy25),default=str,indent=2))
