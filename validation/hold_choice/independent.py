"""Enumerate household plans and validate the frozen three-place report."""
import argparse
from collections import Counter
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


F = Fraction
P = tuple(map(F,("0","1/2","3/5","2/3","3/4","1")))
LOSSES = tuple(map(F,("2","7/2","8")))
MENUS = ("choice","no_direct")
CLOCKS = ("early","late")


def evaluate(p,b,c,hold,price,premium,clock,menu,tie):
    # Both possible outcomes remain in the record even if one has zero mass.
    weights=(p,1-p)
    utility={"A":0,"B":b-premium,"C":c-premium}
    available={"stay":("A","A")}
    if menu=="choice" and price<=100:
        available["direct"]=("C","C")
    cash=100-hold
    if clock=="early":
        cash+=hold  # failure returns the same principal, before the deadline
    failure_options=("A","C") if price<=cash else ("A",)
    fallback=max(failure_options,key=utility.__getitem__)  # A first on zero
    available["hold"]=("B",fallback)
    worth={k:sum(weight*utility[v] for weight,v in zip(weights,plan))
           for k,plan in available.items()}
    finalists={k for k,u in worth.items() if u==max(worth.values())}
    picked="stay" if "stay" in finalists else tie if tie in finalists else next(iter(finalists))
    paths=available[picked]
    exit_prob=sum(weight for weight,location in zip(weights,paths) if location!="A")
    assert 0<=exit_prob<=1
    values={"stay":"0","hold":str(worth["hold"]),
            "direct":int(worth["direct"]) if "direct" in worth else None}
    return dict(values=values,plan=picked,paths=list(paths),exit=str(exit_prob),utility=values[picked])


def compare(p,b,c,hold,price,premium,loss,tie):
    outcomes={}
    for menu,clock in product(MENUS,CLOCKS):
        restraint,extraction=(evaluate(p,b,c,hold,price,r,clock,menu,tie) for r in (premium,0))
        margin=3-loss*(F(extraction["exit"])-F(restraint["exit"]))
        outcomes[menu+"_"+clock]=dict(restraint=restraint,extraction=extraction,margin=str(margin))
    return dict(p=str(p),b=b,c=c,hold=hold,price=price,premium=premium,
                loss=str(loss),priority=tie,outcomes=outcomes)


def decision(x):
    return "extract" if x>0 else "restrain" if x<0 else "tie"


def independent(path):
    with gzip.open(path,"rt",encoding="utf-8") as file:
        header=json.loads(next(file))
        rows=[json.loads(line) for line in file]
    params=tuple(product((0,40),(60,80,120),P,(3,6,8),(2,4),(0,2,8),LOSSES,("direct","hold")))
    assert len(rows)==len(params)==3888
    transitions={m:Counter() for m in MENUS}
    switching={m:Counter() for m in MENUS}
    counts=Counter()
    for vals,observed in zip(params,rows):
        hold,price,p,b,c,premium,loss,tie=vals
        predicted=compare(p,b,c,hold,price,premium,loss,tie)
        assert observed==predicted
        o=predicted["outcomes"]
        for menu in MENUS:
            ea,la=(o[menu+"_"+k] for k in CLOCKS)
            direction=tuple(decision(F(r["margin"])) for r in (ea,la))
            transitions[menu]["->".join(direction)]+=1
            for who in ("restraint","extraction"):
                assert F(ea[who]["utility"])>=F(la[who]["utility"])
                switching[menu][who]+=ea[who]["plan"]!=la[who]["plan"]
            if hold==0 or price<=100-hold or price>100:
                assert ea==la
        def drops(m):
            ex=[F(o[m+"_"+k]["extraction"]["exit"]) for k in CLOCKS]
            return ex[0]-ex[1]
        delta= drops("choice")
        counts["choice_no_loss_when_restricted_loses"]+=delta==0 and drops("no_direct")>0
        counts["choice_retains_extraction_loss"]+=delta>0
        counts["choice_exit_increases_when_late"]+=delta<0
    assert header==dict(rows=len(rows),transitions=transitions,switching=switching,counts=counts)

    # Offset, retained loss and reverse discipline from the locked design.
    s=compare(F(1,2),6,4,40,80,8,F(7,2),"hold")["outcomes"]
    assert s["choice_early"]["extraction"]["exit"]==s["choice_late"]["extraction"]["exit"]=="1"
    assert s["no_direct_late"]["extraction"]["exit"]=="1/2"
    t=compare(F(3,4),6,4,40,80,8,F(7,2),"hold")["outcomes"]
    assert (t["choice_early"]["margin"],t["choice_late"]["margin"])==("-1/2","3/8")
    r=compare(F(3,5),6,4,40,80,2,F(8),"hold")["outcomes"]
    assert (r["choice_early"]["margin"],r["choice_late"]["margin"])==("3","-1/5")
    print("Independent finite household enumeration: 3888 settings; 31104 origin-action policies; 62208 branches.")
    print("Exact report gzip SHA256:",sha256(path.read_bytes()).hexdigest())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report",type=Path,required=True)
    independent(p.parse_args().report)
