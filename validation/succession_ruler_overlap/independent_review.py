"""Alternative cross-product computation of the report, from the pinned extract."""

import csv
from fractions import Fraction as F
import json
from pathlib import Path
import sqlite3


def review():
    here = Path(__file__).resolve().parent
    report = json.loads((here / "report.json").read_text())["variants"]
    source = here.parent / "succession_ruler_records" / "reigns.csv"
    with sqlite3.connect(":memory:") as db, source.open(newline="") as f:
        db.execute("CREATE TABLE r(p INT, a INT, last INT, e INT, k INT, own INT, dow INT)")
        db.executemany("INSERT INTO r VALUES(?,?,?,?,?,?,?)",
                       (tuple(int(r[k]) for k in ("polity", "accession", "last",
                          "terminal_observed", "initial_primogeniture", "authors_deposition",
                          "dow_deposition")) for r in csv.DictReader(f) if r["first"] == r["accession"]))
        for years in (10000, 100, 50, 25):
            key = "by_polity" if years == 10000 else f"by_polity_x_{years}_calendar_year_bins"
            expected = report[key]
            matched = db.execute("""
            WITH bins AS (
              SELECT p, a / ? AS b, k, count(*) AS n, sum(last<a+4 AND e=0) AS u,
                     sum(last<=a+4 AND own=1) AS author, sum(last<=a+4 AND dow=1) AS alt
              FROM r GROUP BY p,b,k
            )
            SELECT x.p,x.n,y.n,x.u,y.u,x.author,y.author,x.alt,y.alt
            FROM bins x JOIN bins y ON x.p=y.p AND x.b=y.b WHERE x.k=0 AND y.k=1
            """, (years,)).fetchall()
            assert len(matched) == expected["shared_strata"]
            assert list(map(sum, zip(*((x, y) for _, x, y, *_ in matched)))) == expected[
                "shared_counts_label_0_1"]
            for exclude in (None, *sorted({row[0] for row in matched})):
                target = (expected["weighted_label_0_minus_1"] if exclude is None else
                          expected["leave_one_shared_polity_out"][str(exclude)])
                totals = [[F(0), F(0)], [F(0), F(0)]]
                normalizer = F(0)
                for p, n, m, u, v, x, y, s, t in matched:
                    if p == exclude:
                        continue
                    normalizer += F(n*m, n+m)
                    for i, (left, right) in enumerate(((x,y), (s,t))):
                        totals[i][0] += F(left*m - (right+v)*n, n+m)
                        totals[i][1] += F((left+u)*m - right*n, n+m)
                for coding, sums in zip(("authors_deposition","dow_deposition"), totals):
                    bounds = [str(x/normalizer) for x in sums] if normalizer else None
                    assert target[coding] == bounds
    print("Matched support counts and all exact weighted and leave-one-polity bounds.")


if __name__ == "__main__":
    review()
