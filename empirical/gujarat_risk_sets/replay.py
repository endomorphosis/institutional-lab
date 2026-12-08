"""Reconcile Table I rounding and reconstruct sharp nested-chain bounds."""
import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
TABLE = HERE / "table.json"
ODD = (3, 5, 7, 9, 11, 13)


def read_pdf(path, table):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != table["pdf_sha256"]:
        raise ValueError("article PDF checksum mismatch")
    pg = str(table["pdf_page"])
    page = subprocess.run(
        ["pdftotext","-layout","-f",pg,"-l",pg,str(path),"-"],
        check=True, capture_output=True, text=True,
    ).stdout.replace(chr(2), ".")
    if not all(token in page for token in ("2131", "TABLE I", "STRUCTURE OF PENALTY STAGE ACTIONS")):
        raise ValueError("wrong PDF table page")
    odd, even = {}, {}
    for line in page.splitlines():
        cells = line.split()
        if not cells or cells[0] not in {str(i) for i in range(3, 15)}:
            continue
        r = int(cells[0])
        if r in ODD and len(cells) == 7 and all(re.fullmatch(r"\d+\.\d", p) for p in cells[1:5]):
            if r in odd:
                raise ValueError("duplicate regulator round")
            odd[r] = (int(cells[5]), [int(p.replace(".", "")) for p in cells[1:5]])
        elif r not in ODD and len(cells) == 4:
            if r in even:
                raise ValueError("duplicate plant round")
            even[r] = int(cells[3])
    actual = [dict(round=r,n=odd[r][0],tenths=odd[r][1],next=even[r+1]) for r in ODD]
    if actual != table["rounds"]:
        raise ValueError("transcribed rows differ from pinned author PDF")


def rounded(n, p):
    """Integer counts whose share rounds to displayed p under half-up rounding."""
    if type(n) is not int or n <= 0 or type(p) is not int or not 0 <= p <= 1000:
        raise ValueError("invalid risk set or displayed share")
    low = max(0, ((2*p-1)*n+1999)//2000)
    high = min(n, ((2*p+1)*n-1)//2000)
    return range(low, high+1)


def action_counts(row):
    n, nxt = row["n"], row["next"]
    if type(nxt) is not int or not 0 <= nxt <= n or len(row["tenths"]) != 4:
        raise ValueError("invalid adjacent risk sets or action cells")
    i,w,p,a = [rounded(n,t) for t in row["tenths"]]
    if n-nxt not in a:
        raise ValueError("reported acceptance conflicts with flow")
    choices = [(x,y,z,n-nxt) for x,y,z in product(i,w,p) if x+y+z == nxt]
    if not choices:
        raise ValueError("no coherent action tuple")
    return choices


def witness(rows, choices, maximize):
    """Synthetic ID ledger witnessing one endpoint; no archived plant IDs."""
    present = list(range(rows[0]["n"]))
    ever = set()
    for row, option in zip(rows, choices, strict=True):
        inspect,warn,punish,accept = (max if maximize else min)(option,key=lambda a:a[2])
        if len(present) != row["n"]:
            raise ValueError("inconsistent witness population")
        favor = (lambda cid: cid in ever) if maximize else (lambda cid: cid not in ever)
        assigned = sorted(present,key=favor)
        punished = assigned[:punish]
        # Remaining continuing cases are assigned to inspect and warn.
        carried = assigned[punish:punish+inspect+warn]
        dismissed = assigned[punish+inspect+warn:]
        present = punished + carried
        if len(dismissed) != accept or len(present) != row["next"]:
            raise ValueError("witness violates round flow")
        ever.update(punished)
    return len(ever)


def range_rat(bounds, n):
    return [str(Fraction(x,n)) for x in bounds]


def build(table):
    rows = table["rounds"]
    if ([r["round"] for r in rows] != list(ODD)
        or any(a["next"]!=b["n"] for a,b in zip(rows,rows[1:]))):
        raise ValueError("wrong round order or inconsistent continuation")
    choices = list(map(action_counts,rows))
    original = rows[0]["n"]
    out = []
    for row, option in zip(rows,choices,strict=True):
        p = [a[2] for a in option]
        interval = [min(p),max(p)]
        out.append(dict(round=row["round"],n=row["n"],next=row["next"],
                        possible_action_counts=len(option),punish_count=interval,
                        survivor_share=range_rat(interval,row["n"]),
                        original_share=range_rat(interval,original)))
    lower = max(r["punish_count"][0] for r in out)
    upper = min(original,sum(r["punish_count"][1] for r in out))
    if lower != witness(rows,choices,False) or upper != witness(rows,choices,True):
        raise ValueError("marginal range not sharp for these risk sets")
    return dict(doi=table["doi"],pdf_sha256=table["pdf_sha256"],rounds=out,
                ever_punished=dict(counts=[lower,upper],
                                   original_share=range_rat([lower,upper],original)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pdf",type=Path)
    opt = cli.parse_args()
    table = json.loads(TABLE.read_text())
    if opt.pdf is not None:
        read_pdf(opt.pdf,table)
    print(json.dumps(build(table),indent=2))
