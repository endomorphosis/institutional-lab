"""Reproduce the NYC AHS deadline sensitivity without household-level data."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).parent
DESIGN = "e5283313f8d292b8a13d320f1dd019c782296b4a0d5658b87a9bce2dc609547f"
TOLERANCE = F(1,20)


def read_table():
    return json.loads((HERE/"table4.json").read_bytes())


def extract(hist):
    out=[]
    for day,n in hist:
        if type(day) is not int or type(n) is not int or day < 0 or n <= 0:
            raise ValueError("invalid synthetic histogram")
        out.extend([day]*n)
    return sorted(out)


def summary(days,t):
    n=len(days)
    if n==0 or n%2:
        raise ValueError("expected a positive even denominator")
    center=[days[n//2-1],days[n//2]]
    return dict(n=n,sum=sum(days),middle=center,median=F(sum(center),2),
                mean=F(sum(days),n),on_time=sum(x<=t for x in days))


def bound(groups,t):
    a,m,p=[groups[k] for k in ("acquisition","master_lease","pooled")]
    if a["complete"]+m["complete"]!=p["complete"] or any(
        item["complete"]<=0 or item["complete"]%2 for item in (a,m,p)
    ):
        raise ValueError("median rule requires two positive even subgroups")
    am,mm,pm=[F(item["median"]) for item in (a,m,p)]
    if not (am+TOLERANCE<=t<min(mm,pm)-TOLERANCE):
        raise ValueError("group or pooled median does not separate at deadline")
    if t+2*(am+TOLERANCE) >= 2*(pm-TOLERANCE):
        raise ValueError("pooled median cannot rule out the threshold equality case")
    return dict(acquisition_min=a["complete"]//2,
                master_lease_max=m["complete"]//2-1,
                pooled_weak_max=p["complete"]//2,
                rate_gap_min=F(1,m["complete"]),
                equality_case_pooled_center_sum_cap=t+2*(am+TOLERANCE),
                pooled_center_sum_floor=2*(pm-TOLERANCE))


def contrast(a,m,x,y):
    # Counts of qualifying versus all observations in each route.
    return F(x,a)-F(y,m)


def completion_range(a,m,missing,count_a):
    na,nm=a["n"]+count_a,m["n"]+missing-count_a
    short_a,short_m=a["on_time"],m["on_time"]
    return (contrast(na,nm,short_a,short_m+missing-count_a),
            contrast(na,nm,short_a+count_a,short_m))


def witness(a,m,missing,count_a,short_a,short_m):
    total_a,total_m=a["n"]+count_a,m["n"]+missing-count_a
    x,y=a["on_time"]+short_a,m["on_time"]+short_m
    return dict(acquisition=[x,total_a],master_lease=[y,total_m],
                gap=contrast(total_a,total_m,x,y))


def report():
    table=read_table()
    g,t=table["groups"],table["deadline_days"]
    first,second=(extract(table["synthetic_histograms"][k]) for k in ("acquisition","master_lease"))
    a,m,p=(summary(data,t) for data in (first,second,sorted(first+second)))
    summaries=dict(acquisition=a,master_lease=m,pooled=p)
    for k,v in summaries.items():
        stated=g[k]
        if v["n"]!=stated["complete"] or any(abs(v[z]-F(stated[z]))>TOLERANCE
                                               for z in ("median","mean")):
            raise ValueError("synthetic summaries do not match table")
    limit=bound(g,t)
    if contrast(a["n"],m["n"],a["on_time"],m["on_time"]) != limit["rate_gap_min"]:
        raise ValueError("complete-case lower bound is not attained")
    omitted=table["placement_extract"]-p["n"]
    fills=[[k,*completion_range(a,m,omitted,k)] for k in range(omitted+1)]
    h=omitted//2
    return dict(schema="nyc-ahs-deadline-v1",design_sha256=DESIGN,
                placement_extract=table["placement_extract"],missing=omitted,
                cutoff=t,observed_table=g,conditional_complete_case_bound=limit,
                synthetic_complete_case=summaries,conditional_missing_split_ranges=fills,
                strict_reversal_splits=sum(lo<0<hi for _,lo,hi in fills),
                fixed_half_split=dict(omitted=[h,omitted-h],short_day=15,long_day=90,
                    lower=witness(a,m,omitted,h,0,omitted-h),
                    upper=witness(a,m,omitted,h,h,0)))


def verify_pdf(path):
    pin=json.loads((HERE/"sources.json").read_bytes())["study"]
    b=path.read_bytes()
    if (len(b),sha256(b).hexdigest()) != (pin["bytes"],pin["sha256"]):
        raise ValueError("primary PDF pin mismatch")
    table=read_table()

    def page(number):
        n=str(number)
        return subprocess.check_output(["pdftotext","-layout","-f",n,"-l",n,str(path),"-"],encoding="utf-8")

    methods, results=[page(n) for n in pin["pdf_pages"]]
    if not re.search(r"households placed to AHS units[^\n]*\(n="+str(table["placement_extract"])+r"\)",methods):
        raise ValueError("placement extract count missing")
    names={"acquisition":"Acquisition sites","master_lease":"Master lease sites","pooled":"All households"}
    for k,label in names.items():
        s=table["groups"][k]
        pattern=rf"{label}\s+\(n={s['complete']}\)\s+{re.escape(s['median'])} days\s+{re.escape(s['mean'])} days"
        if not re.search(pattern,results):
            raise ValueError("Table 4 transcription mismatch")
    if "with complete inspection and move-in data" not in results:
        raise ValueError("published complete-case qualifier missing")


def render():
    if sha256((HERE/"DESIGN.md").read_bytes()).hexdigest()!=DESIGN:
        raise ValueError("design pin mismatch")
    return json.dumps(report(),default=str,indent=2,sort_keys=True)+"\n"


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source",type=Path)
    cli.add_argument("--output",type=Path,required=True)
    opt=cli.parse_args()
    if opt.source:
        verify_pdf(opt.source)
    opt.output.write_text(render(),encoding="utf-8")
