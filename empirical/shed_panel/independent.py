"""Independently verify broad SHED panel statistics with an in-memory SQL join."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
import io
import json
from pathlib import Path
import re
import sqlite3
import zipfile


HERE = Path(__file__).parent
EARLIER = ("shedid","EF3_e","EF3_e_iflag")
LATER = (*EARLIER,"panel_weight","EF5C","EF5D","EF8_g","EF5C_iflag","EF5D_iflag","EF8_g_iflag")


def attach(db, path, source, table, columns):
    data = path.read_bytes()
    if len(data)!=source["bytes"] or sha256(data).hexdigest()!=source["sha256"]:
        raise ValueError("Unexpected SHED input size or hash")
    fields = columns
    db.execute(f"CREATE TABLE {table} (" + fields[0] + " TEXT PRIMARY KEY NOT NULL," +
               ",".join(f"{k} TEXT NOT NULL" for k in fields[1:]) + ")")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        assert archive.namelist()==[source["member"]]
        assert archive.getinfo(source["member"]).file_size==source["member_bytes"]
        with io.TextIOWrapper(archive.open(source["member"]),encoding="utf-8-sig",newline="") as stream:
            reader=csv.reader(stream,strict=True)
            head=next(reader)
            assert len(head)==len(set(head))
            positions=tuple(head.index(k) for k in columns)
            def items():
                for raw in reader:
                    assert len(raw)==len(head)
                    selected=tuple(raw[j] for j in positions)
                    assert selected[0] and selected[1] in ("Yes","No") and selected[2] in ("0","1")
                    yield selected
            db.executemany(f"INSERT INTO {table} VALUES ("+",".join("?" * len(fields))+")",items())


def quantum(s):
    if s=="":
        return None
    if not re.fullmatch(r"(?:[0-9]+(?:\.[0-9]{1,4})?|\.[0-9]{1,4})",s):
        raise ValueError("Bad panel weight form")
    units=10000*Fraction(s)
    if units.denominator!=1 or units<=0:
        raise ValueError("Panel weight must be positive exact units")
    return int(units)


def make_link(db, first_path, second_path):
    sources=json.loads((HERE/"sources.json").read_text())
    attach(db,first_path,sources["microdata_2024"],"old",EARLIER)
    attach(db,second_path,sources["microdata_2025"],"new",LATER)
    db.create_function("quantum",1,quantum,deterministic=True)
    db.execute("""
        CREATE TEMP TABLE link AS
        SELECT (o.EF3_e='Yes') AS lag,(n.EF3_e='Yes') AS cur,quantum(n.panel_weight) AS w,
            CASE n.EF8_g WHEN 'Not selected' THEN 0
                 WHEN 'Borrowed or received money from friends or family' THEN 1 END AS outcome,
            (o.EF3_e_iflag='0' AND n.EF3_e_iflag='0' AND n.EF5C_iflag='0'
             AND n.EF5D_iflag IN ('0','') AND n.EF8_g_iflag IN ('0','')) AS complete
        FROM old o INNER JOIN new n USING(shedid)
        WHERE quantum(n.panel_weight) IS NOT NULL
    """)
    assert not db.execute("SELECT 1 FROM link WHERE w IS NULL").fetchone()
    assert not db.execute("""
        SELECT 1 FROM new n LEFT JOIN old o USING(shedid)
        WHERE quantum(n.panel_weight) IS NOT NULL AND o.shedid IS NULL
    """).fetchone()
    assert not db.execute("SELECT 1 FROM new WHERE EF5C_iflag NOT IN ('0','1')").fetchone()
    for item in ("EF5D","EF8_g"):
        assert not db.execute(
            f"SELECT 1 FROM new WHERE {item}<>'' AND {item}_iflag NOT IN ('0','1')").fetchone()
    assert not db.execute("""
        SELECT 1 FROM new WHERE
        NOT ((EF5C='No' AND EF5D='') OR (EF5C='Yes' AND EF5D IN ('No','Yes')))
        OR NOT ((EF5D='No' AND EF8_g='') OR
                ((EF5C='No' OR EF5D='Yes') AND
                 EF8_g IN ('Not selected','Borrowed or received money from friends or family')))
        OR (EF5D='' AND EF5D_iflag NOT IN ('0','')) OR (EF8_g='' AND EF8_g_iflag NOT IN ('0',''))
    """).fetchone()


def cube(db,predictor,target,where,mass):
    cells = {(x,y):(0,0) for x in (0,1) for y in (0,1)}
    for x,y,n,w in db.execute(f"SELECT {predictor},{target},count(*),sum({mass}) "
                               f"FROM link WHERE ({where}) GROUP BY 1,2"):
        assert x in (0,1) and y in (0,1)
        cells[x,y]=n,w
    if not all(n>=20 for n,w in cells.values()):
        return None
    return tuple(cells[x,y][1] for x,y in ((0,0),(0,1),(1,0),(1,1)))


def bps(x,y):
    return round(Fraction(10000*x,y))


def summarize(cells):
    if cells is None:
        return None
    a,b,c,d=cells
    t=a+b+c+d
    return dict(selected_bps=bps(c+d,t),outcome_bps=bps(b+d,t),
                outcome_given_selected_bps=bps(d,c+d),outcome_given_unselected_bps=bps(b,a+b),
                capture_bps=bps(d,b+d))


def sign(x):
    return "positive" if x>0 else "negative" if x<0 else "zero"


def covariance(cells):
    if cells is None:
        return None
    a,b,c,d=cells
    return sign(a*d-b*c)


def report(db):
    n,r=db.execute("SELECT count(*),sum(outcome IS NOT NULL) FROM link").fetchone()
    out=dict(schema="shed-panel-v1",design_sha256=sha256((HERE/"DESIGN.md").read_bytes()).hexdigest(),
             joined_n=n,routed_n=r)
    for k,m in (("weighted","w"),("unweighted","1")):
        out[k]=dict(persistence=summarize(cube(db,"lag","cur","1",m)),
                    lag=summarize(cube(db,"lag","outcome","outcome IS NOT NULL",m)),
                    current=summarize(cube(db,"cur","outcome","outcome IS NOT NULL",m)))
    p=cube(db,"lag","outcome","complete=1 AND outcome IS NOT NULL","w")
    q=cube(db,"cur","outcome","complete=1 AND outcome IS NOT NULL","w")
    diff=None
    if p is not None and q is not None:
        assert p[1]+p[3]==q[1]+q[3]
        diff=sign(q[3]-p[3])
    out["no_imputation_direction"]=dict(lag=covariance(p),current=covariance(q),
                                         capture_current_minus_lag=diff)
    return out


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--old",type=Path,required=True)
    parser.add_argument("--new",type=Path,required=True)
    parser.add_argument("--report",type=Path,required=True)
    args=parser.parse_args()
    with sqlite3.connect(":memory:") as db:
        db.execute("PRAGMA temp_store=MEMORY")
        make_link(db,args.old,args.new)
        actual=report(db)
        assert json.loads(args.report.read_text(encoding="utf-8"))==actual
    print(f"Independent SHED join and aggregate replay agree: {actual['joined_n']} linked adults; "
          f"{actual['routed_n']} in outcome scope. No linked respondent records exported.")


if __name__=="__main__":
    main()
