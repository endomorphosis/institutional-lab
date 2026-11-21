"""Derive cell counts directly from the archive, then reweight integer cross-products."""
import csv
from fractions import Fraction as F
import json
from pathlib import Path
import sqlite3
import sys


def audit(archive):
    report = json.loads(Path(__file__).with_name("report.json").read_text())
    with sqlite3.connect(":memory:") as db, archive.open(encoding="utf-8", newline="") as f:
        db.execute("CREATE TABLE panel (polity INT, year INT, label INT, kin INT)")
        columns = ("id_country", "year", "primogeniture", "successor_closefamily")
        db.executemany("INSERT INTO panel VALUES (?,?,?,?)",
                       (tuple(int(float(row[k])) for k in columns)
                        for row in csv.DictReader(f, delimiter="\t")
                        if float(row["reign_end"]) and float(row["naturaldeath"])
                        and not float(row["dum_interregnum"])))
        total = db.execute("SELECT count(*) FROM panel").fetchone()[0]
        assert total == report["natural_deaths"] == 453
        pooled = dict(db.execute("SELECT label, sum(kin)*1.0/count(*) FROM panel GROUP BY label"))
        assert abs(float(F(report["pooled_label_1_minus_0"])) - (pooled[1] - pooled[0])) < 1e-15
        for width in (0, 100, 50, 25):
            label = f"polity_x_{width}" if width else "polity"
            expected = report["variants"][label]
            grouped = db.execute("""
                SELECT polity, CASE WHEN :w=0 THEN NULL ELSE (year/:w)*:w END AS slot,
                       sum(label=0), sum(label=1), sum(kin*(label=0)), sum(kin*(label=1))
                FROM panel GROUP BY polity,slot ORDER BY polity,slot
            """, {"w": width}).fetchall()
            shared = [r for r in grouped if r[2]*r[3]]
            assert expected["strata"] == len(grouped) and expected["shared_strata"] == len(shared)
            assert expected["shared_counts"] == [sum(r[j] for r in shared) for j in (2, 3)]
            assert expected["outside_shared_counts"] == [sum(r[j] for r in grouped) -
                                                          sum(r[j] for r in shared) for j in (2, 3)]
            assert [(r["polity"], r["calendar_start"], *r["n"], *r["kin"])
                    for r in expected["detail"]] == shared

            def direct(rows):
                denom = sum(F(a*b, a+b) for _, _, a, b, _, _ in rows)
                numer = sum(F(a*y-b*x, a+b) for _, _, a, b, x, y in rows)
                return str(numer/denom) if denom else None

            assert expected["weighted_label_1_minus_0"] == direct(shared)
            drops = {str(r[0]): direct([s for s in shared if s[0] != r[0]]) for r in shared}
            assert expected["shared_polities"] == len(drops)
            assert expected["leave_one_polity_out"] == drops
    print("Independent SQL matches four supports, all stratum cells and all deletion estimates.")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
