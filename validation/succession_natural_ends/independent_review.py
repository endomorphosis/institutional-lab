"""Check published cells directly against the 2021 raw archive using SQL."""

import csv
from fractions import Fraction
import json
from pathlib import Path
import sqlite3
import sys


def audit(path):
    root = Path(__file__).parent
    expected = json.loads((root / "report.json").read_text())
    with sqlite3.connect(":memory:") as db, path.open(encoding="utf-8", newline="") as file:
        db.execute("""CREATE TABLE raw (p INT, r INT, interregnum INT, done INT,
                   death INT, own INT, dow INT, kin INT, primogeniture INT)""")
        cols = ("id_country", "id_reign", "dum_interregnum", "reign_end", "naturaldeath",
                "deposed_our", "deposed_dow", "successor_closefamily", "primogeniture")
        db.executemany("INSERT INTO raw VALUES (?,?,?,?,?,?,?,?,?)",
                       (tuple(int(float(row[c])) for c in cols)
                        for row in csv.DictReader(file, delimiter="\t")))
        assert db.execute("SELECT count(*) FROM raw").fetchone() == (13823,)
        db.execute("CREATE VIEW ending AS SELECT * FROM raw WHERE NOT interregnum AND done")
        total = db.execute("SELECT count(*) FROM ending").fetchone()[0]
        all_reigns = db.execute("SELECT count(*) FROM (SELECT p,r FROM raw WHERE NOT interregnum GROUP BY p,r)").fetchone()[0]
        assert total == expected["terminal_observed"]
        assert all_reigns - total == expected["excluded_no_terminal"]
        assert not db.execute("SELECT 1 FROM ending WHERE death AND (own OR dow)").fetchone()
        assert not db.execute("SELECT 1 FROM raw WHERE death AND NOT done AND NOT interregnum").fetchone()
        with (root / "terminal_codes.csv").open() as f:
            csv_rows = [tuple(map(int, row)) for row in list(csv.reader(f))[1:]]
        assert csv_rows == db.execute("SELECT p,r,death,kin FROM ending ORDER BY p,r").fetchall()

        def check_cell(clause, target):
            n, close = db.execute("SELECT count(*), sum(kin) FROM ending WHERE " + clause).fetchone()
            assert target == dict(n=n, close_family=close, close_family_share=str(Fraction(close, n)))

        for name, where in (("natural_death", "death"), ("deposed_both", "own AND dow"),
                            ("deposed_authors_only", "own AND NOT dow"),
                            ("deposed_dow_only", "dow AND NOT own"),
                            ("neither_coded", "NOT death AND NOT own AND NOT dow")):
            check_cell(where, expected["successor_by_terminal_codes"][name])
        for label in (0, 1):
            check_cell(f"death AND primogeniture={label}",
                       expected["natural_death_successor_by_archived_terminal_primogeniture_label"][str(label)])
    print("Raw SQL independently matches every retained row and all seven reported cells.")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
