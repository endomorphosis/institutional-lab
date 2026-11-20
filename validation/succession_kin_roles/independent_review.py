"""Independently tabulate the raw archive by directly selecting terminal event rows."""

import csv
from fractions import Fraction as F
import json
from pathlib import Path
import sqlite3
import sys


def review(source):
    got = json.loads(Path(__file__).with_name("report.json").read_text())
    cols = ("id_country", "id_reign", "year", "ascension", "primogeniture", "reign_end",
            "deposedcat_perp", "deposedcat_succ", "deposed_our", "dum_interregnum")
    with sqlite3.connect(":memory:") as db, source.open(newline="", encoding="utf-8") as f:
        db.execute("CREATE TABLE p (" + ",".join(c+" INT" for c in cols) + ")")
        db.executemany("INSERT INTO p VALUES(?,?,?,?,?,?,?,?,?,?)", (
            tuple(int(float(row[k])) for k in cols)
            for row in csv.DictReader(f, delimiter="\t")))
        both = db.execute("""
            SELECT deposedcat_perp,deposedcat_succ,count(*)
            FROM p WHERE deposed_our=1 AND reign_end=1
            GROUP BY deposedcat_perp,deposedcat_succ
        """).fetchall()
        assert {(a,b):c for a,b,c in both} == {(2,2):91,(2,1):34,(1,2):6,(1,1):55}
        table = [[next((n for x,y,n in both if (x,y)==(a,b)),0) for b in (2,1)] for a in (2,1)]
        assert got["all_observed_events"]["actor_by_successor_matrix_0_1"] == table
        for label in (0,1):
            for h in (1,5,10):
                mat = [[0,0],[0,0]]
                n = risk = 0
                for count,end,t,actor,succ in db.execute("""
                    WITH observations AS (
                      SELECT id_country,id_reign,min(year) earliest,max(year) latest,
                             min(ascension) accession FROM p WHERE dum_interregnum=0
                      GROUP BY id_country,id_reign
                    )
                    SELECT count(*),z.reign_end,z.year-o.accession,z.deposedcat_perp,z.deposedcat_succ
                    FROM observations o JOIN p x USING (id_country,id_reign)
                    JOIN p z USING (id_country,id_reign)
                    WHERE x.year=o.earliest AND o.earliest=o.accession AND x.primogeniture=?
                    AND z.year=o.latest
                    GROUP BY z.reign_end,z.year-o.accession,z.deposedcat_perp,z.deposedcat_succ
                """,(label,)):
                    n += count
                    if actor and t < h:
                        mat[int(actor==1)][int(succ==1)] += count
                    if not end and t+1 < h:
                        risk += count
                exp = got["accession_labels_and_inclusive_year_bins"][str(label)][str(h)]
                assert (n,risk,mat) == (exp["cohort_n"],exp["unresolved_before_horizon"],
                                        exp["actor_by_successor_matrix_0_1"])
                e = sum(mat[1])
                assert exp["close_actor_share_bounds"] == [str(F(e,n)),str(F(e+risk,n))]
    print("Raw SQL agrees on all four role cells and six accession-horizon tables.")


if __name__ == "__main__":
    review(Path(sys.argv[1]))
