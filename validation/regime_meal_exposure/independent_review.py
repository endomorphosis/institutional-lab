"""Independent phase-row accounting in SQLite and alternate-order decomposition."""
from fractions import Fraction as F
import json
import sqlite3
import sys


def review(report):
    db = sqlite3.connect(":memory:")
    db.execute("""CREATE TABLE phase (
        cell INTEGER, tick INTEGER, pid INTEGER, role TEXT, opened INTEGER, units INTEGER,
        PRIMARY KEY (cell,tick,pid))""")
    metadata = report["cells"]
    for i, cell in enumerate(metadata):
        founders = dict(cell["founders"])
        for t, rows in enumerate(cell["phase"], 1):
            assert {r[0] for r in rows} == set(founders)
            for pid, opened, units in rows:
                assert units is None or (opened and units in (0, 1, 2))
                role = cell["placement"][founders[pid]]
                db.execute("INSERT INTO phase VALUES (?,?,?,?,?,?)",
                           (i, t, pid, role, opened, units))
    tallies = {}
    for key, role, possible, opened, reached, units in db.execute("""
        SELECT cell, role, COUNT(*), SUM(opened), COUNT(units), COALESCE(SUM(units),0)
        FROM phase GROUP BY cell,role
        UNION ALL
        SELECT cell, 'all_founders', COUNT(*), SUM(opened), COUNT(units), COALESCE(SUM(units),0)
        FROM phase GROUP BY cell
    """):
        row = dict(possible=possible, opening=opened, reached=reached, units=units)
        assert metadata[key]["counts"][role] == row
        tallies[key, role] = row

    assert len(tallies) == len(metadata)*4
    for env, by_role in report["summary"].items():
        selected = [i for i, c in enumerate(metadata) if env in ("pooled", c["environment"])]
        for role, out in by_role.items():
            packed = []
            for gate in (False, True):
                subset = [tallies[i, role] for i in selected if metadata[i]["exit_enabled"] == gate]
                arm = out["on" if gate else "off"]
                packed.append((len(subset), *(sum(row[k] for row in subset)
                                               for k in ("reached", "units"))))
                x, o, n, m = (sum(row[k] for row in subset)
                              for k in ("possible", "opening", "reached", "units"))
                assert (x, o, n, m) == tuple(arm[k] for k in ("possible", "opening", "reached", "units"))
                assert arm["not_alive_at_opening"] == x-o
                assert arm["opened_but_missed_phase"] == o-n
                assert arm["units_per_reached"] == (str(F(m, n)) if n else None)
            (w, n0, m0), (w1, n1, m1) = packed
            assert w == w1 > 0
            assert out["change_units_per_world"] == str(F(m1-m0, w))
            if n0 and n1:
                # Compare both sequential paths through the intermediate
                # (new attendance, old rate) and (old attendance, new rate).
                j, k = F(m0*n1, n0), F(m1*n0, n1)
                assert out["reach_component_per_world"] == str((j-m0 + m1-k)/(2*w))
                assert out["intake_component_per_world"] == str((k-m0 + m1-j)/(2*w))
            else:
                assert out["reach_component_per_world"] is None
                assert out["intake_component_per_world"] is None
    return db.execute("SELECT COUNT(*) FROM phase").fetchone()[0]


if __name__ == "__main__":
    print("Independent phase-row review:", review(json.load(sys.stdin)))
