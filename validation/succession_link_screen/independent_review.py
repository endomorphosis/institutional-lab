"""Recount linkage criteria with a relational join over raw records and child slots."""
import csv
import json
from pathlib import Path
import sqlite3
import sys


def check(path):
    out = json.loads(Path(__file__).with_name("report.json").read_text())
    with sqlite3.connect(":memory:") as db, path.open() as f:
        db.execute("""CREATE TABLE panel (
         p INT, r INT, ord INT, y INT, asc INT, inter INT, death INT, done INT,
         label INT, outgoing INT, incoming INT, birth INT)""")
        db.execute("CREATE TABLE slots (p INT, r INT, birth INT)")
        keys = ("id_country", "id_reign", "order", "year", "ascension", "dum_interregnum",
                "naturaldeath", "reign_end", "primogeniture", "successor_closefamily",
                "predecessor_closefamily", "birth")
        panels, slots = [], []
        for r in csv.DictReader(f, delimiter="\t"):
            values = tuple(None if r[k] in ("", ".") else int(float(r[k])) for k in keys)
            if values[3] == values[4] or (not values[5] and values[6] and values[7]):
                panels.append(values)
            if not values[5] and values[6] and values[7]:
                slots.extend((values[0], values[1], int(float(r[f"child{i}_birth"])))
                             for i in range(1, 21) if float(r[f"child_{i}"]))
        db.executemany("INSERT INTO panel VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", panels)
        db.executemany("INSERT INTO slots VALUES(?,?,?)", slots)
        db.execute("""CREATE TABLE link AS SELECT a.p,a.r,a.label,a.outgoing,a.y,
                      b.r next,b.inter,b.y next_year,b.incoming,b.birth,
                      min(c.birth) oldest,sum(c.birth=b.birth) matches
                      FROM panel a LEFT JOIN panel b ON a.p=b.p AND b.ord=a.ord+1 AND b.y=b.asc
                      LEFT JOIN slots c ON a.p=c.p AND a.r=c.r
                      WHERE a.death AND a.done AND NOT a.inter GROUP BY a.p,a.r""")
        assert db.execute("SELECT count(*) FROM link").fetchone() == (out["natural_death_ends"],)
        exclusions = dict(db.execute("""
            SELECT CASE WHEN next IS NULL THEN 'no_observed_next_order_accession'
              WHEN inter THEN 'next_order_interregnum'
              WHEN y<>next_year THEN 'next_order_different_calendar_year'
              WHEN birth IS NULL THEN 'missing_successor_birth_year'
              ELSE 'birth_year_comparable' END AS status,count(*) FROM link GROUP BY status
         """).fetchall())
        assert exclusions == out["statuses"]
        common = "NOT inter AND y=next_year"
        total, mismatch, compare, any_match, nonkin = db.execute(f"""
            SELECT count(*), sum(outgoing<>incoming), count(birth),
                   sum(matches>0), sum(matches>0 AND NOT outgoing) FROM link WHERE {common}
         """).fetchone()
        assert (total,mismatch,compare,any_match,nonkin) == tuple(out[k] for k in (
            "same_year_links", "direction_flags_disagree", "comparable_birth_years",
            "matches_any_living_child_birth_year", "matching_but_outgoing_nonkin"))
        strict = dict(db.execute(f"""
            SELECT cast(label AS TEXT),count(*) FROM link WHERE {common}
            AND matches=1 AND birth=oldest AND y-birth>=18 AND outgoing AND incoming GROUP BY label
         """).fetchall())
        assert strict == out["strict_by_terminal_label"]
        assert sum(strict.values()) == out["unique_oldest_18_and_both_kin"]
    print("Raw relational join matches every status and birth-year compatibility aggregate.")


if __name__ == "__main__":
    check(Path(sys.argv[1]))
