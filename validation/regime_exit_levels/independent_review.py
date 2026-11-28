"""Independent SQL review of placement-aggregate levels, pairing, and signs."""
from fractions import Fraction
import json
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parents[1]


def review(source, result):
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE observations (
            ecology TEXT, seed INTEGER, placement TEXT, exit INTEGER, role TEXT,
            metric TEXT, value INTEGER, PRIMARY KEY (ecology,seed,placement,exit,role,metric)
        );
        CREATE VIEW levels AS
            SELECT * FROM observations
            UNION ALL
            SELECT ecology, seed, placement, exit, 'all_sites', metric, SUM(value)
            FROM observations GROUP BY ecology,seed,placement,exit,metric;
        CREATE VIEW changes AS
            SELECT a.ecology, a.seed, a.placement, a.role, a.metric,
                   a.value AS off, b.value AS on_value, b.value - a.value AS delta
            FROM levels a JOIN levels b USING (ecology,seed,placement,role,metric)
            WHERE a.exit = 0 AND b.exit = 1;
    """)
    metrics = ("founder_meals", "founder_survivors", "resident_population")
    db.executemany("INSERT INTO observations VALUES (?,?,?,?,?,?,?)", (
        (block["environment"], block["seed"], ",".join(cell["placement"]),
         cell["exit_enabled"], site["initial_regime"], metric, site[metric])
        for block in source["blocks"] for cell in block["cells"]
        for site in cell["sites"] for metric in metrics
    ))
    reported = {(p["environment"], p["seed"], ",".join(p["placement"]), role, m):
                (row["off"], row["on"], row["change"])
                for p in result["pairs"] for m, by_scope in p["outcomes"].items()
                for role, row in by_scope.items()}
    expected = {tuple(row[:5]): tuple(row[5:]) for row in db.execute("SELECT * FROM changes")}
    assert reported == expected
    assert len(expected) == len(result["pairs"]) * 12
    for label, by_metric in result["summary"].items():
        clause, params = ("", ()) if label == "pooled" else ("WHERE ecology=?", (label,))
        rows = db.execute(f"""
            SELECT metric, role, COUNT(*), SUM(off), SUM(on_value), SUM(delta),
                   SUM(delta<0), SUM(delta=0), SUM(delta>0), MIN(delta), MAX(delta)
            FROM changes {clause} GROUP BY metric,role
        """, params)
        count = 0
        for metric, role, n, off, on, d, neg, tie, pos, lo, hi in rows:
            assert by_metric[metric][role] == dict(
                n=n, off_total=off, on_total=on, change_total=d,
                off_mean=str(Fraction(off, n)), on_mean=str(Fraction(on, n)),
                change_mean=str(Fraction(d, n)), negative=neg, ties=tie, positive=pos,
                min_change=lo, max_change=hi)
            count += 1
        assert count == 12
    return len(expected)


if __name__ == "__main__":
    count = review(json.loads((ROOT / "regime_placement_exit/report.json").read_text()),
                   json.loads((ROOT / "regime_exit_levels/report.json").read_text()))
    print(f"Independent SQL review: {count} paired metric/scope rows")
