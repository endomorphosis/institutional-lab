"""Independent official-margin and Gale–Ryser sharpness check."""
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
import subprocess

HERE=Path(__file__).resolve().parent
PIN="f0e2cd09d9d6e65d2c1ec902023f0cd63fccf58db349a277bc50c0342899d898"


def source(path):
    assert sha256(path.read_bytes()).hexdigest()==PIN
    text=subprocess.check_output(
        ["pdftotext","-f","1","-l","2","-layout",str(path),"-"],text=True)
    assert "Official Cumulative Results" in text and "07/15/2024" in text
    assert "6/18/2024" in text
    ballots=set(map(int,re.findall(r"(\d+) of 1453 = ",text)))
    assert ballots=={446}
    out=[[],[],[]]
    names=[]
    for block in re.split(r"Recall of ",text)[1:]:
        names.append(block.split(",")[0])
        for column,label in zip(out,("YES","NO","Undervotes:"),strict=True):
            matches=re.findall(r"^\s*"+label+r"\s+(\d+)",block,re.M)
            assert len(matches)==1
            column.append(int(matches[0]))
        assert re.search(r"Overvotes:\s+0\s+0",block)
    assert names==["Andrea Gilland","John Harvey","Michael Gregory","Rob Ladd"]
    return ballots.pop(),out


def balanced_mincap(group,degree_sum,t):
    # For any t, min(t,d) is concave in the degree d. Repeatedly move
    # one degree from a larger to a smaller row if they differ by 2+.
    # This preserves the group's bounds and maximizes every GR RHS.
    if group==0:
        assert degree_sum==0
        return 0
    d,r=divmod(degree_sum,group)
    return (group-r)*min(d,t)+r*min(d+1,t)


def feasible(n,yes,k,hit):
    total=sum(yes)
    # Rows are partitioned by whether their binary degree reaches k.
    # Enumerate every possible subtotal of the hit group. Within either
    # group one balanced degree sequence dominates all other GR RHSs.
    min_hi=max(k*hit,total-(k-1)*(n-hit))
    max_hi=min(4*hit,total)
    top=sorted(yes,reverse=True)
    sums=[sum(top[:j]) for j in range(1,5)]
    for high in range(min_hi,max_hi+1):
        low=total-high
        if all(lhs<=balanced_mincap(hit,high,j)+balanced_mincap(n-hit,low,j)
               for j,lhs in enumerate(sums,1)):
            return True
    return False


def verify_witness(n,cols,table,k,v):
    assert isinstance(table,dict)
    observed=[[0]*4 for _ in range(3)]
    m=0
    for label,count in table.items():
        assert len(label)==4 and set(label)<=set("YNU") and type(count) is int and count>0
        m+=count*(label.count("Y")>=k)
        for j,c in enumerate(label):
            observed["YNU".index(c)][j]+=count
    assert sum(table.values())==n and observed==cols and m==v


def replay(n,cols,r):
    assert set(r)=={"returned_ballots","yes","no","undervotes","strict_majority","bounds"}
    assert r["returned_ballots"]==n and [r[k] for k in ("yes","no","undervotes")]==cols
    assert all(sum(a)==n for a in zip(*cols,strict=True))
    half=n//2+1
    assert r["strict_majority"]==half
    assert len(r["bounds"])==4
    for k,b in enumerate(r["bounds"],1):
        assert set(b)=={"k","lower","upper","lower_witness","upper_witness","majority"} and b["k"]==k
        possible=[j for j in range(n+1) if feasible(n,cols[0],k,j)]
        lo,hi=b["lower"],b["upper"]
        assert possible and (lo,hi)==(min(possible),max(possible))
        # Explicit adjacent negative controls, independent of witness tables.
        assert lo==0 or not feasible(n,cols[0],k,lo-1)
        assert hi==n or not feasible(n,cols[0],k,hi+1)
        for endpoint,v in (("lower",lo),("upper",hi)):
            verify_witness(n,cols,b[endpoint+"_witness"],k,v)
        assert b["majority"]==("guaranteed" if lo>=half else "not_reachable" if hi<half else "possible")
    bad=[line.copy() for line in cols]
    bad[1][0]-=1
    bad[2][0]+=1
    b=r["bounds"][0]
    try:
        verify_witness(n,bad,b["lower_witness"],1,b["lower"])
    except AssertionError:
        pass
    else:
        raise AssertionError("incorrect split of non-Yes margin was accepted")


if __name__=="__main__":
    default=next((x for x in (Path("../gervais-official.pdf"),HERE.parents[2]/"gervais-official.pdf")
                  if x.exists()),HERE.parents[2]/"gervais-official.pdf")
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pdf",type=Path,nargs="?",default=default)
    pdf=cli.parse_args().pdf
    n,cols=source(pdf)
    replay(n,cols,json.loads((HERE/"report.json").read_bytes()))
    print("Literal official-margin audit passed: 4 questions, 1788 Gale–Ryser count checks, "
          "8 ternary endpoint witnesses, and mismatched No/undervote rejection.")
