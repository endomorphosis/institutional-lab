"""Historical NHS transfer-choice fixture and paired queue-fallback policies."""
import argparse
from fractions import Fraction as Q
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
WITNESSES = {
    "released_more_moves": (1,1,3,Q(0),8,1),
    "protected_more_moves": (1,1,3,Q(1,2),8,1),
    "tie_stays": (1,1,3,Q(2),8,1),
}


def read(name):
    return json.loads((HERE/name).read_text(encoding="utf-8"))


def verify_sources(directory):
    pins=read("sources.json")
    paths={}
    for k,p in pins.items():
        path=directory/p["local_name"]
        data=path.read_bytes()
        if len(data)!=p["bytes"] or hashlib.sha256(data).hexdigest()!=p["sha256"]:
            raise ValueError(f"source pin mismatch: {path.name}")
        paths[k]=path
    sussex=paths["sussex_announcement_2023"].read_text(encoding="utf-8")
    page=pins["hny_annual_report_2024"]["pdf_page"]
    hny=subprocess.check_output(["pdftotext","-f",str(page),"-l",str(page),
                                 str(paths["hny_annual_report_2024"]),"-"],encoding="utf-8")
    page=pins["uhn_board_2023"]["pdf_page"]
    with tempfile.TemporaryDirectory() as work:
        out=str(Path(work)/"p")
        subprocess.run(["pdftoppm","-f",str(page),"-l",str(page),"-r","180","-png",
                        str(paths["uhn_board_2023"]),out],check=True,
                       stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
        uhn=subprocess.check_output(["tesseract",f"{out}-{page}.png","stdout"],
                                    encoding="utf-8",stderr=subprocess.PIPE,
                                    env={**os.environ,"OMP_THREAD_LIMIT":"1"})
    fields=((sussex,(r"waiting longer than 40 weeks",r"appointment within the next eight weeks",
                     r"found within eight weeks of starting the process[^.<]+keep their position")),
            (hny,(r"of mutual aid, and national",r"initiated digital mutual aid",
                  r"over 200 patients moved between providers")),
            (uhn,(r"NGH",r"PIDMAS 200 patients opted for alternative provision")))
    for text,anchors in fields:
        txt=" ".join(text.split())
        for pat in anchors:
            if not re.search(pat,txt,re.IGNORECASE):
                raise ValueError(f"source passage not reproduced: {pat}")
    return len(pins)


def policy(n_fast,n_burden,lost,search,gain,burden):
    f,b=Q(n_fast,4),Q(n_burden,4)
    if min(f,b,lost,search,burden)<0 or f+b>1 or gain<=0:
        raise ValueError("invalid matched decision parameters")
    none=1-f-b
    potential=f*gain-b*min(burden,lost)-none*lost-search
    wants=potential>0
    return dict(potential_gain=potential,requests=wants,
                realized_gain=potential if wants else Q(0),
                moves=(f+(b if burden<lost else 0)) if wants else Q(0),
                improving_moves=f if wants else Q(0))


def compare(case):
    a,b,l,c,g,d=case
    return dict(protected=policy(a,b,0,c,g,d),released=policy(a,b,l,c,g,d))


def cases():
    weights=[(f,b) for f in range(5) for b in range(5-f)]
    for (f,b),l,c,g,d in itertools.product(weights,(0,1,3,6),
                                            (Q(0),Q(1,2),Q(1),Q(2)),(2,4,8),(0,1,3,6)):
        yield f,b,l,c,g,d


def build():
    totals=dict(protected_more_requests=0,released_more_requests=0,
                protected_more_moves=0,released_more_moves=0,move_ties=0,
                protected_more_improving_moves=0,released_more_improving_moves=0,
                protection_strict_gain=0,release_strict_gain=0,
                both_request_released_more_moves=0)
    count=0
    for case in cases():
        a,b=compare(case).values()
        count+=1
        totals["protected_more_requests"]+=a["requests"] and not b["requests"]
        totals["released_more_requests"]+=b["requests"] and not a["requests"]
        totals["protected_more_moves"]+=a["moves"]>b["moves"]
        totals["released_more_moves"]+=a["moves"]<b["moves"]
        totals["move_ties"]+=a["moves"]==b["moves"]
        totals["protected_more_improving_moves"]+=a["improving_moves"]>b["improving_moves"]
        totals["released_more_improving_moves"]+=a["improving_moves"]<b["improving_moves"]
        totals["protection_strict_gain"]+=a["realized_gain"]>b["realized_gain"]
        totals["release_strict_gain"]+=a["realized_gain"]<b["realized_gain"]
        totals["both_request_released_more_moves"]+=a["requests"] and b["requests"] and a["moves"]<b["moves"]
    return dict(grid_pairs=count,totals=totals,observations=read("observations.json"),
                witnesses={name:dict(case=list(case),**compare(case)) for name,case in WITNESSES.items()})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    opt=parser.parse_args()
    if opt.source_dir is not None:
        verify_sources(opt.source_dir)
    opt.output.write_text(json.dumps(build(),indent=2,sort_keys=True,default=str)+"\n",
                          encoding="utf-8")


if __name__=="__main__":
    main()
