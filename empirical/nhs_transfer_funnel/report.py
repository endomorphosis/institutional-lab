"""Historical NHS exit funnel and fixed-request mechanical headroom."""
import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE=Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE/name).read_text(encoding="utf-8"))


def verify_sources(directory):
    pins=read("sources.json")
    text={}
    for key,pin in pins.items():
        path=directory/pin["local_name"]
        data=path.read_bytes()
        if len(data)!=pin["bytes"] or hashlib.sha256(data).hexdigest()!=pin["sha256"]:
            raise ValueError(f"source pin mismatch: {path.name}")
        page=str(pin["pdf_page"])
        raw=subprocess.check_output(["pdftotext","-f",page,"-l",page,"-layout",str(path),"-"],
                                    encoding="utf-8")
        text[key]=" ".join(raw.split())
    anchors=[
        ("nottinghamshire", r"ICB received (\d+) requests from patients who had been clinically "
         r"validated and met the key criteria\. Capacity was identified for (\d+) patients and "
         r"(\d+) of these patients accepted the offer"),
        ("uhnm", r"as of 31 October 2023\. A1 ([\d,]+).*?"
         r"as of 1 December 2023\. A2 ([\d,]+).*?as of 1 December 2023\. A3 (Zero|[\d,]+)"),
    ]
    outputs=[]
    for key,pattern in anchors:
        hit=re.search(pattern,text[key])
        if hit is None:
            raise ValueError(f"scoped stage passage not reproduced: {key}")
        outputs.append(tuple(0 if x=="Zero" else int(x.replace(",","")) for x in hit.groups()))
    o=read("observations.json")
    keys=(("requests","capacity_identified","accepted_alternative_care"),
          ("waiting_40_weeks_or_more_oct31","contacted_by_dec1","referred_by_dec1"))
    for (name,_), extracted, fields in zip(anchors,outputs,keys):
        if extracted!=tuple(o[name][k] for k in fields):
            raise ValueError(f"staged source extraction mismatch: {name}")
    return len(outputs)


def capacity_bounds(requests,room,accepted,k,allow_existing=False):
    if (not all(type(x) is int for x in (requests,room,accepted,k))
            or not 0<=accepted<=room<=requests or not 0<=k<=requests-room):
        raise ValueError("invalid nested count or capacity limit")
    upper=(room if allow_existing else accepted)+k
    return [accepted,upper]


def target_state(bounds,target):
    lo,hi=bounds
    return dict(possible=hi>=target, guaranteed=lo>=target)


def build():
    record=read("observations.json")["nottinghamshire"]
    n,m,a=[record[k] for k in ("requests","capacity_identified","accepted_alternative_care")]
    target=(n+1)//2
    willingness=capacity_bounds(n,m,a,0,True)
    cases=[]
    for k in range(n-m+1):
        cap=capacity_bounds(n,m,a,k)
        joint=capacity_bounds(n,m,a,k,True)
        cases.append(dict(k=k, capacity_only=cap, joint=joint,
                          capacity_target=target_state(cap,target),
                          joint_target=target_state(joint,target)))
    return dict(schema_version=1,
                observed=dict(requests=n,capacity_identified=m,accepted=a,
                              capacity_not_identified=n-m,identified_not_accepted=m-a,
                              capacity_fraction=str(Fraction(m,n)),
                              acceptance_given_identified=str(Fraction(a,m)),
                              acceptance_per_request=str(Fraction(a,n))),
                synthetic=dict(half_request_target=target,willingness_only=willingness,
                               willingness_only_target=target_state(willingness,target),
                               first_possible_capacity_only=next(c["k"] for c in cases if c["capacity_target"]["possible"]),
                               first_possible_joint=next(c["k"] for c in cases if c["joint_target"]["possible"]),
                               cases=cases),
                scope=dict(whole_society_calibration=False, linked_foreign_denominator=False,
                           clinical_outcome_inferred=False))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--sources",type=Path)
    cli.add_argument("--output",type=Path,required=True)
    opt=cli.parse_args()
    if opt.sources is not None:
        verify_sources(opt.sources)
    opt.output.write_text(json.dumps(build(),indent=2,sort_keys=True)+"\n",encoding="utf-8")
