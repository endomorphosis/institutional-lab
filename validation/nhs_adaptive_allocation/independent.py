"""Independently replay adaptive allocations by propagating joint state mass."""
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
import subprocess

HERE=Path(__file__).resolve().parent
PIN="7de5572e13912914109dc82db3b5ebfed421e1178f0c85036434bdd36bd5a178"
MODES=("finite","iid")
SCENARIOS={f"uncertain_{m}":(((18,30),(3,120)),(p,1-p))
           for m,p in (("1_4",F(1,4)),("1_2",F(1,2)),("3_4",F(3,4)))}
SCENARIOS["known_equal"]=(((9,60),),(F(1),))
BUDGETS=(1,2,4,8)


def official(path):
    assert sha256(path.read_bytes()).hexdigest()==PIN
    txt=subprocess.check_output(["pdftotext","-layout",str(path),"-"],text=True)
    words=" ".join(txt.split())
    m=re.search(r"ICB received (\d+) requests from patients who had been clinically validated "
                r"and met the key criteria\. Capacity was identified for (\d+) patients and "
                r"(\d+) of these patients",words)
    assert m is not None
    requests,capacity,accepted=map(int,m.groups())
    assert "accepted" in words[m.end():m.end()+130]
    assert (requests,capacity,accepted)==(277,97,70)
    return capacity-accepted,requests-capacity,accepted


def evaluate(mode,scenario,sizes,budget):
    worlds,prior=SCENARIOS[scenario]
    opening=tuple((tuple(s),tuple(N-x for N,x in zip(sizes,s,strict=True))) for s in worlds)

    def push(stock,masses,action,succeed):
        stocks=[]; weights=[]
        for (yes,no),w in zip(stock,masses,strict=True):
            left=(yes if succeed else no)[action]
            total=yes[action]+no[action]
            assert 0<total
            weights.append(w*F(left,total) if w else F(0))
            yy,nn=list(yes),list(no)
            if mode=="finite" and w and left:
                (yy if succeed else nn)[action]-=1
            stocks.append((tuple(yy),tuple(nn)))
        return tuple(stocks),tuple(weights)

    @lru_cache(None)
    def decide(stock,masses,steps):
        if not steps or not any(masses):
            return F(0),0
        vals=[]
        for action in (0,1):
            s1,m1=push(stock,masses,action,True)
            s0,m0=push(stock,masses,action,False)
            assert sum(m1)+sum(m0)==sum(masses)
            vals.append(sum(m1)+decide(s1,m1,steps-1)[0]+decide(s0,m0,steps-1)[0])
        which=int(vals[1]>vals[0])
        return vals[which],which

    # For a fixed number of draws, each position has the same marginal
    # success chance by exchangeability even though finite draws differ jointly.
    fixed=max((sum(w*(F(x*a,sizes[0])+F((budget-x)*b,sizes[1]))
                   for (a,b),w in zip(worlds,prior,strict=True)),x)
              for x in range(budget+1))
    value,first=decide(opening,prior,budget)
    assert value>=fixed[0]
    children=[None,None]
    if budget>1:
        children=[decide(*push(opening,prior,first,success),budget-1)[1]
                  for success in (True,False)]
    return dict(mode=mode,scenario=scenario,budget=budget,static=str(fixed[0]),
                static_pool0=fixed[1],adaptive=str(value),gain=str(value-fixed[0]),first=first,
                after_success=children[0],after_failure=children[1])


def main(path):
    n0,n1,observed=official(path)
    r=json.loads((HERE/"report.json").read_bytes())
    assert set(r)=={"sizes","observed_acceptances","rows"}
    assert r["sizes"]==[n0,n1] and r["observed_acceptances"]==observed
    built=[evaluate(mode,scenario,(n0,n1),b)
           for mode in MODES for scenario in SCENARIOS for b in BUDGETS]
    for a,b in zip(r["rows"],built,strict=True):
        assert a==b, (a,b)
    positive=sum(F(a["gain"])>0 for a in built)
    print(f"Literal allocation audit passed: 32 exact rows, 152 fixed splits, "
          f"{positive} positive feedback gains, and official 277/97/70 funnel.")


if __name__=="__main__":
    default=HERE.parents[2]/"source"/"notts-pidmas-2024.pdf"
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pdf",nargs="?",type=Path,default=default)
    main(cli.parse_args().pdf)
