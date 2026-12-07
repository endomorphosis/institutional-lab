"""Reproduce the privacy-safe aggregate cube directly in SQLite."""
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
CUBE_PIN = "b44d95298fee799831c5650d9b7332422e18d931fb28115aba8d0fcfa93496b4"
ZIP_PIN = "a4ab3f7d042f16d63626b1af9aeb6f0b8a0b39e412fa94b87265bc67fe26de14"
CUBE_COLUMNS = ("imputed", "route", "savings", "cash", "family_hyp", "family_actual", "n", "w")
CHECKBOX = tuple("EF3_" + a for a in "abcdefgh")
ITEMS = (*CHECKBOX, "EF5C", "EF5D", "EF8_g", "EF7", "EF7A")
NEEDED = ("weight", "dov_ef7", *ITEMS, *(s + "_iflag" for s in ITEMS))


def sql_cube(source):
    """Use only the selected inputs, aggregate in RAM, emit no source rows."""
    if sha256(source.read_bytes()).hexdigest() != ZIP_PIN:
        raise ValueError("Unexpected SHED ZIP SHA256")
    with sqlite3.connect(":memory:") as db:
        db.execute("PRAGMA temp_store=MEMORY")
        fields = ["w INTEGER", "split TEXT", *(k + " TEXT" for k in NEEDED[2:])]
        db.execute("CREATE TABLE answers(" + ",".join(fields) + ")")
        with zipfile.ZipFile(source) as bundle:
            assert bundle.namelist() == ["public2025.csv"]
            with io.TextIOWrapper(bundle.open("public2025.csv"), encoding="utf-8-sig", newline="") as stream:
                raw = csv.reader(stream, strict=True)
                header = next(raw)
                assert len(header) == len(set(header)) == 815
                pos = [header.index(k) for k in NEEDED]
                def tuples():
                    for row in raw:
                        assert len(row) == len(header)
                        w, *needed = (row[i] for i in pos)
                        assert re.fullmatch(r"(?:[0-9]+(?:\.[0-9]{1,4})?|\.[0-9]{1,4})",w)
                        unit = Fraction(w)*10000
                        assert unit.denominator == 1 and unit > 0
                        yield int(unit), *needed
                db.executemany("INSERT INTO answers VALUES (" + ",".join("?" * len(pos)) + ")", tuples())
        assert db.execute("SELECT COUNT(*) FROM answers").fetchone()[0] == 12934
        bad_boxes = " OR ".join(s + " NOT IN ('Yes','No')" for s in CHECKBOX)
        bad_flags = " OR ".join(s + "_iflag NOT IN ('0','1')" for s in ITEMS)
        assert not db.execute("SELECT 1 FROM answers WHERE " + bad_boxes + " OR " + bad_flags).fetchone()
        bad_route = """
            SELECT 1 FROM answers WHERE
            NOT ((EF5C='No' AND EF5D='') OR (EF5C='Yes' AND EF5D IN ('No','Yes')))
            OR NOT (((EF5C='No' OR EF5D='Yes') AND
                         EF8_g IN ('Not selected','Borrowed or received money from friends or family'))
                    OR (EF5D='No' AND EF8_g=''))
            OR (EF5D='' AND EF5D_iflag<>'0') OR (EF8_g='' AND EF8_g_iflag<>'0')
            OR NOT ((split='1' AND EF7 IN ('Under $100','$100 to $499','$500 to $999',
                             '$1,000 to $1,999','$2,000 or more') AND EF7A='')
                   OR (split='0' AND EF7A IN ('Under $100','$100 to $499','$500 to $999',
                             '$1,000 to $1,999','$2,000 to $4,999','$5,000 or more') AND EF7=''))
            OR (EF7='' AND EF7_iflag<>'0') OR (EF7A='' AND EF7A_iflag<>'0')
        """
        assert not db.execute(bad_route).fetchone()
        checked_flags = [f"({a}_iflag='1')" for a in (*CHECKBOX,"EF5C")]
        checked_flags.extend(f"({a}<>'' AND {a}_iflag='1')" for a in ("EF5D","EF8_g","EF7","EF7A"))
        base_flags = " OR ".join(checked_flags)
        no_other = " AND ".join(f"EF3_{a}='No'" for a in "bdefgh")
        rows = db.execute(f"""
            WITH cube AS (
                SELECT ({base_flags}) AS imputed,
                 CASE WHEN EF5C='No' THEN 'unpaid'
                      WHEN EF5D='Yes' THEN 'difficult_paid' ELSE 'outside' END AS route,
                 CASE coalesce(nullif(EF7,''),EF7A)
                      WHEN 'Under $100' THEN 'low' WHEN '$100 to $499' THEN 'middle'
                      ELSE 'high' END AS savings,
                 ((EF3_a='Yes' OR EF3_c='Yes') AND {no_other}) AS cash,
                 (EF3_e='Yes') AS family_hyp,
                 CASE WHEN EF8_g='' THEN '-' WHEN EF8_g='Not selected' THEN '0'
                      ELSE '1' END AS family_actual, w
                FROM answers
            )
            SELECT imputed,route,savings,cash,family_hyp,family_actual,count(*),sum(w)
            FROM cube GROUP BY 1,2,3,4,5,6 ORDER BY 1,2,3,4,5,6
        """).fetchall()
    return rows


def cube_digest(rows):
    # The canonical serialization is used only as a reproducibility checksum.
    # Neither the fine cells nor the serialization is an output artifact.
    with io.StringIO(newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(CUBE_COLUMNS)
        writer.writerows(rows)
        return sha256(stream.getvalue().encode("utf-8")).hexdigest()


def compare(projection, digest, path=HERE/"report.json"):
    def rate(num, den):
        return str(Fraction(num,den)) if den else None
    def overlap_counts(n, a, b):
        # Fill the b yes answers first outside, then first inside the a group.
        lo = b-min(b,n-a)
        hi = min(b,a)
        for k in (lo,hi):
            assert all(x>=0 for x in (k,a-k,b-k,n-a-b+k))
        return [rate(lo,n),rate(hi,n)]
    with sqlite3.connect(":memory:") as db:
        db.execute("PRAGMA temp_store=MEMORY")
        db.execute("""CREATE TABLE x(i,r,s,c,h,a,n,w,
                   PRIMARY KEY(i,r,s,c,h,a))""")
        db.executemany("INSERT INTO x VALUES (?,?,?,?,?,?,?,?)",projection)
        samples={}
        for name,f in (("released","1"),("no_imputation","i=0")):
            conditions={"all":"1","routed":"a<>'-'","unpaid":"r='unpaid'",
                        "difficult_paid":"r='difficult_paid'","outside":"a='-'",
                        "actual_0":"a='0'","actual_1":"a='1'"}
            groups,linked={},{}
            for group,where in conditions.items():
                condition=f"({f}) AND ({where})"
                n,w,lo,mid,hi,c,h=db.execute(f"""SELECT sum(n),sum(w),sum(w*(s='low')),
                    sum(w*(s='middle')),sum(w*(s='high')),sum(w*c),sum(w*h)
                    FROM x WHERE {condition}""").fetchone()
                assert lo+mid+hi==w
                groups[group]=dict(n=n,w=w,cash_only=rate(c,w),hypothetical=rate(h,w),
                    savings_weight=dict(low=lo,middle=mid,high=hi),
                    savings_can_400=[rate(hi,w),rate(w-lo,w)])
                if group in ("routed","unpaid","difficult_paid"):
                    cells={}
                    for xx,yy,n2,w2 in db.execute(
                            f"SELECT h,a,sum(n),sum(w) FROM x WHERE {condition} GROUP BY h,a"):
                        assert yy in ("0","1")
                        cells[str(xx)+yy]=dict(n=n2,w=w2)
                    assert set(cells)=={"00","01","10","11"}
                    assert sum(row["n"] for row in cells.values())==n
                    t,u,v,j=(cells[k]["w"] for k in ("00","01","10","11"))
                    a=u+j
                    assert sum((t,u,v,j))==w and h==v+j
                    linked[group]=dict(cells=cells,observed_overlap=rate(j,w),
                        margins_overlap=overlap_counts(w,h,a),independent_overlap=rate(h*a,w*w),
                        actual_rate=rate(a,w),hyp_rate=rate(h,w),
                        actual_given_hyp=rate(j,h),hyp_given_actual=rate(j,a))
            samples[name]=dict(groups=groups,linked=linked)
    expected=dict(schema="shed-liquidity-v1",
                  projection_sha256=digest,
                  design_sha256=sha256(path.with_name("DESIGN.md").read_bytes()).hexdigest(),
                  weight_scale=10000,samples=samples)
    assert json.loads(path.read_text(encoding="utf-8"))==expected

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw",required=True,type=Path)
    opt = parser.parse_args()
    projection = sql_cube(opt.raw)
    digest = cube_digest(projection)
    if digest != CUBE_PIN:
        raise ValueError("Transient SHED cube digest differs")
    n = sum(r[-2] for r in projection)
    w = sum(r[-1] for r in projection)
    assert (len(projection),n) == (86,12934)
    assert w == 129339866
    compare(projection,digest)
    print(f"Independent SHED cube: {len(projection)} cells; {n} responses; exact weight units {w}; both sample reports exact.")


if __name__ == "__main__":
    main()
