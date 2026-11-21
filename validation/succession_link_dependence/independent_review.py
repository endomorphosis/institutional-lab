"""Cross-check the signature partition using raw archival rows and SQL."""
import csv
import json
from pathlib import Path
import sqlite3
import sys


def check(src):
    root = Path(__file__).parent
    reference = json.loads((root / "report.json").read_text())
    with sqlite3.connect(":memory:") as db, src.open() as f:
        db.execute("CREATE TABLE boundary (p INT,r INT,id INT,born TEXT,name TEXT,y INT,a INT,e INT)")
        keys = ("id_country", "id_reign", "id_monarch", "birth", "name", "year", "ascension", "reign_end")
        for raw in csv.DictReader(f, delimiter="\t"):
            ns = tuple(int(float(raw[k])) for k in keys[:3] + keys[5:])
            if ns[-1] or ns[3] == ns[4]:
                db.execute("INSERT INTO boundary VALUES(?,?,?,?,?,?,?,?)",
                           (*ns[:3], raw["birth"], raw["name"], *ns[3:]))
        db.execute("CREATE TABLE links (p INT,a INT,b INT,label INT)")
        with (root.parent / "succession_link_screen/screen.csv").open() as retained:
            db.executemany("INSERT INTO links VALUES(?,?,?,?)", (
                tuple(int(r[k]) for k in ("polity", "former_reign", "next_reign", "terminal_label"))
                for r in csv.DictReader(retained) if r["matches_unique_oldest_18_and_both_kin"] == "1"))
        db.create_function("normal", 1, lambda t: " ".join(t.casefold().split()))
        db.execute("""CREATE TABLE cross AS
         SELECT l.*,f.id id0,s.id id1,f.y ending,
                normal(f.name) n0,normal(s.name) n1,cast(f.born AS INT) b0,cast(s.born AS INT) b1
         FROM links l JOIN boundary f ON l.p=f.p AND l.a=f.r AND f.e=1
                      JOIN boundary s ON l.p=s.p AND l.b=s.r AND s.y=s.a""")
        assert db.execute("SELECT count(*) FROM cross").fetchone() == (reference["rows"],)
        assert db.execute("SELECT count(*) FROM (SELECT DISTINCT id0,id1 FROM cross)").fetchone() == (
            reference["archival_id_pairs"],)
        assert not db.execute("SELECT 1 FROM cross WHERE n0='' OR n1='' OR b0=0 OR b1=0 LIMIT 1").fetchone()
        cells = db.execute("""SELECT count(*),min(label),max(label) FROM cross
                               GROUP BY ending,n0,b0,n1,b1""").fetchall()
        assert len(cells) == reference["distinct_exact_signatures_or_unknown_singletons"]
        assert sum(n>1 for n,_,_ in cells) == reference["groups_with_multiple_rows"]
        assert sum(n for n,_,_ in cells if n>1) == reference["rows_in_repeated_groups"]
        grouped = {}
        for year, a, x, b, y, p, first, last, label in db.execute(
                "SELECT ending,n0,b0,n1,b1,p,a,b,label FROM cross ORDER BY p,a,b"):
            grouped.setdefault((year, a, x, b, y), []).append([p, first, last, label])
        details = sorted((k[0], links, len({r[-1] for r in links}) > 1)
                         for k, links in grouped.items() if len(links) > 1)
        assert details == sorted((x["terminal_year"], x["links"], x["mixed_labels"])
                                 for x in reference["repeated_reign_links"])
        assert reference["label_patterns"] == {
            "only_0":sum(hi==0 for _,_,hi in cells),
            "only_1":sum(lo==1 for _,lo,_ in cells),
            "mixed":sum(lo!=hi for _,lo,hi in cells)}
    print("Raw relational check confirms signature, ID-pair and mixed-label totals.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
