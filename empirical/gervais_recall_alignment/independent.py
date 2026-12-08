"""Audit exact ternary margins and sharp mayor/council contrast endpoints."""
from fractions import Fraction as F
from pathlib import Path
import argparse
import json
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from gervais_recall_joint.independent import source  # the previous independent raw PDF reader


def witness(n,cols,patterns):
    margins=[[0]*4 for _ in range(3)]
    groups=dict.fromkeys("YNU",0)
    for votes,multiplicity in patterns.items():
        assert len(votes)==4 and set(votes)<=set("YNU")
        assert type(multiplicity) is int and multiplicity>0
        for j,c in enumerate(votes):
            margins["YNU".index(c)][j]+=multiplicity
        if votes[1:].count("Y")>=2:
            groups[votes[0]]+=multiplicity
    assert sum(patterns.values())==n and margins==cols
    return (groups["Y"],groups["N"]+groups["U"],groups["N"])


def verify(n,cols,r):
    assert set(r)=={"returned_ballots","yes","no","undervotes","threshold",
                    "components","contrasts","witnesses"}
    assert r["returned_ballots"]==n and [r[k] for k in ("yes","no","undervotes")]==cols
    assert r["threshold"]==2
    m,no,und=[a[0] for a in cols]
    assert m+no+und==n
    rest=no+und
    total=sum(cols[0][1:])
    # Charge all possible marks outside Y and one inside Y, then each
    # inside-Y qualified ballot can cover only two remaining marks.
    min_y=(max(0,total-3*rest-m)+1)//2
    components=("mayor_yes","mayor_non_yes","mayor_no")
    targets=((m,min_y,m),(rest,0,rest),(no,0,no))
    assert r["components"]=={k:dict(denominator=d,lower=l,upper=h)
                             for k,(d,l,h) in zip(components,targets,strict=True)}
    end=r["witnesses"]
    assert set(end)=={"lower","upper"}
    l=witness(n,cols,end["lower"])
    u=witness(n,cols,end["upper"])
    assert l==(min_y,rest,no) and u==(m,0,0)
    expected={}
    for i,k,d in ((1,"non_yes",rest),(2,"explicit_no",no)):
        low=F(l[0],m)-F(l[i],d)
        high=F(u[0],m)-F(u[i],d)
        assert low==F(min_y,m)-1<0<high==1
        expected[k]=dict(lower=str(low),upper=str(high))
    assert r["contrasts"]==expected
    # Yes and total untouched; one No incorrectly becomes an undervote.
    bad=[line.copy() for line in cols]
    bad[1][1]-=1
    bad[2][1]+=1
    try:
        witness(n,bad,end["lower"])
    except AssertionError:
        pass
    else:
        raise AssertionError("No/undervote mismatch accepted")


if __name__=="__main__":
    default=next((x for x in (Path("../gervais-official.pdf"),HERE.parents[2]/"gervais-official.pdf")
                  if x.exists()),HERE.parents[2]/"gervais-official.pdf")
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pdf",type=Path,nargs="?",default=default)
    n,cols=source(cli.parse_args().pdf)
    verify(n,cols,json.loads((HERE/"report.json").read_bytes()))
    print("Literal alignment audit passed: 4 official margin triples, 2 ternary endpoint witnesses, "
          "2 sharp contrasts, and mismatched No/undervote rejection.")
