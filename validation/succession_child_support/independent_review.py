"""Independent flat child-slot projection and grouped SQL checks."""
import csv
import json
from pathlib import Path
import sqlite3
import sys


def audit(source):
    root = Path(__file__).parent
    report = json.loads((root / "report.json").read_text())
    with sqlite3.connect(":memory:") as db, source.open() as f:
        db.execute("CREATE TABLE slots (p INT, r INT, yr INT, birth INT, living INT, label INT, kin INT)")
        def records():
            for row in csv.DictReader(f, delimiter="\t"):
                if [float(row[k]) for k in ("dum_interregnum", "reign_end", "naturaldeath")] != [0, 1, 1]:
                    continue
                p, r, y, label, kin = [int(float(row[k])) for k in
                                      ("id_country", "id_reign", "year", "primogeniture", "successor_closefamily")]
                yield p, r, y, None, 0, label, kin
                for i in range(1, 21):
                    if float(row[f"child_{i}"]):
                        yield p, r, y, int(float(row[f"child{i}_birth"])), 1, label, kin
        db.executemany("INSERT INTO slots VALUES (?,?,?,?,?,?,?)", records())
        db.execute("""CREATE TABLE screen AS WITH oldest AS
                   (SELECT p,r, sum(living) n, min(birth) first, max(yr) year, max(label) label, max(kin) kin
                   FROM slots GROUP BY p,r) SELECT a.p,a.r,a.n,a.year-a.first age,
                   (SELECT count(*) FROM slots s WHERE s.p=a.p AND s.r=a.r AND s.birth=a.first) ties,
                   a.label,a.kin FROM oldest a""")
        with (root / "child_support.csv").open() as csvfile:
            expected = [tuple(int(x) if x else None for x in r) for r in list(csv.reader(csvfile))[1:]]
        assert expected == db.execute("SELECT p,r,n,age,ties FROM screen ORDER BY p,r").fetchall()
        for label, target in ((None, report["pooled"]), *(report["by_terminal_label"].items())):
            where = "1" if label is None else "label=" + str(int(label))
            n, no_child, other_kin = db.execute(
                f"SELECT count(*),sum(n=0),sum((n=0)*kin) FROM screen WHERE {where}").fetchone()
            assert [n,no_child,other_kin] == [target[k] for k in
                    ("n","no_recorded_living_child","close_family_but_no_recorded_living_child")]
            for age, cell in target["by_minimum_birth_year_difference"].items():
                assert db.execute(f"SELECT count(*),sum(kin),sum(ties>1) FROM screen WHERE {where} AND age>=?",
                                  (int(age),)).fetchone() == tuple(cell[k] for k in
                    ("possible_recorded_adult_child", "also_coded_close_family", "oldest_birth_year_tied"))
    print("Independent SQL confirms all 453 child summaries and nine age-screen cells.")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
