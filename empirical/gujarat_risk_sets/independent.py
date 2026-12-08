"""Re-read Table I and enumerate literal integer action/count endpoint witnesses."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import argparse
import json
import re
import subprocess

HERE=Path(__file__).resolve().parent
PIN="0009a44b9f8ce6f2d6e6a3450efd27a6640011724792615a372cf6136dc651bc"
DOI="10.3982/ECTA12876"


def table(pdf):
    assert sha256(pdf.read_bytes()).hexdigest()==PIN
    extracted=subprocess.check_output(
        ["pdftotext","-f","9","-l","9","-layout",str(pdf),"-"],
        text=True,
    )
    assert re.search(r"REGULATORY DISCRETION\s+2131",extracted)
    assert "STRUCTURE OF PENALTY STAGE ACTIONS" in extracted
    assert "stage ends when the machine accepts" in extracted
    cells={}
    for line in extracted.split("15+", 1)[0].splitlines():
        # pdftotext may render the paper's decimal glyph as a period or STX.
        raw=line.replace("\x02",".").split()
        if raw and raw[0] in {str(i) for i in range(3,15)}:
            r=int(raw[0])
            assert r not in cells
            cells[r]=raw[1:]
    assert sorted(cells)==list(range(3,15))
    result=[]
    for r in range(3,14,2):
        actions=[int(F(v)*10) for v in cells[r][:4]]
        n=int(cells[r][4]); nxt=int(cells[r+1][2])
        if r<13:
            assert nxt==int(cells[r+2][4])
        result.append(dict(round=r,n=n,tenths=actions,next=nxt))
    return dict(doi=DOI,pdf_sha256=PIN,pdf_page=9,printed_page=2131,
                columns=["inspect","warn","punish","accept"],rounds=result)


def action_counts(row):
    n=row["n"]
    # Recover the displayed one-decimal percentage by exact half-up
    # rounding, rather than forming production's inverse inequality.
    domains=[]
    for expected in row["tenths"]:
        hits=[]
        for k in range(n+1):
            raw=F(1000*k,n)+F(1,2)
            if raw.numerator//raw.denominator==expected:
                hits.append(k)
        assert hits
        domains.append(hits)
    return [t for t in product(*domains) if sum(t)==n and n-t[-1]==row["next"]]


def witnesses(rows,counts,distinct):
    chastised=set()
    assigned={}
    for i in reversed(range(len(rows))):
        allowed=set(range(rows[i]["next"]))
        p=counts[i][2]
        order=sorted(allowed-chastised)+sorted(allowed&chastised) if distinct else sorted(allowed)
        selected=set(order[:p])
        assert len(selected)==p and selected<=allowed
        assigned[i]=selected
        chastised|=selected
    # Create exact four-way partitions, checking continuity on the same IDs.
    for i,row in enumerate(rows):
        here=set(range(row["n"]))
        allowed=set(range(row["next"]))
        ends=here-allowed
        punish=assigned[i]
        remainder=sorted(allowed-punish)
        inspect=set(remainder[:counts[i][0]])
        warn=set(remainder[counts[i][0]:])
        assert (len(inspect),len(warn),len(punish),len(ends))==counts[i]
        groups=(inspect,warn,punish,ends)
        assert set.union(*groups)==here and sum(map(len,groups))==len(here)
        if i+1<len(rows):
            assert here-ends==set(range(rows[i+1]["n"]))
    return len(chastised)


def main(pdf):
    pin=table(pdf)
    assert pin==json.loads((HERE/"table.json").read_bytes())
    original=pin["rounds"][0]["n"]
    all_t=[action_counts(r) for r in pin["rounds"]]
    result=[]
    for row,tuples in zip(pin["rounds"],all_t,strict=True):
        assert tuples
        lo,hi=min(t[2] for t in tuples),max(t[2] for t in tuples)
        result.append(dict(round=row["round"],n=row["n"],next=row["next"],
                           possible_action_counts=len(tuples),punish_count=[lo,hi],
                           survivor_share=[str(F(k,row["n"])) for k in (lo,hi)],
                           original_share=[str(F(k,original)) for k in (lo,hi)]))
    rows=pin["rounds"]
    low=min(witnesses(rows,t,False) for t in product(*all_t))
    high=max(witnesses(rows,t,True) for t in product(*all_t))
    # Generic set bounds match constructive endpoints in this fixture.
    assert low==max(min(t[2] for t in s) for s in all_t)
    assert high==sum(max(t[2] for t in s) for s in all_t)
    expected=dict(doi=DOI,pdf_sha256=PIN,rounds=result,
                  ever_punished=dict(counts=[low,high],
                                      original_share=[str(F(k,original)) for k in (low,high)]))
    actual=json.loads((HERE/"report.json").read_bytes())
    assert actual.keys()==expected.keys()
    for k in expected:
        assert actual[k]==expected[k], (k,actual[k],expected[k])
    print(f"Literal table audit passed: 6 rounds, {sum(map(len,all_t))} integral action tuples, "
          f"{low}–{high} ever-punished chains with exact nested endpoint ledgers.")


if __name__=="__main__":
    default=next((x for x in (Path("../author-table.pdf"),HERE.parents[2]/"author-table.pdf")
                  if x.exists()),HERE.parents[2]/"author-table.pdf")
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("pdf",type=Path,nargs="?",default=default)
    main(cli.parse_args().pdf)
