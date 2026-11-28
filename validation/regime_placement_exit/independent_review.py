"""Reconstruct fixed-origin and resident outcomes and swap contrasts from raw replay.

Reads the extended report on stdin. Does not import the assay or simulator.
"""
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import permutations, product
import json
import sqlite3
import sys

ROLES = ("neo_monarchy", "resident_vote", "hereditary")
METRICS = ("founder_meals", "founder_survivors", "resident_population")


def review(report):
    design = report["design"]
    db = sqlite3.connect(":memory:")
    db.execute("""CREATE TABLE observations (
        environment TEXT, seed INTEGER, site INTEGER, hold INTEGER, role TEXT,
        gate INTEGER, meals INTEGER, survivors INTEGER, residents INTEGER,
        PRIMARY KEY(environment,seed,site,hold,role,gate)
    )""")
    expected_blocks = set(product(design["environments"], design["seeds"]))
    assert len(report["blocks"]) == len(expected_blocks)
    assert {(b["environment"], b["seed"]) for b in report["blocks"]} == expected_blocks
    for block in report["blocks"]:
        assert len(block["cells"]) == 12
        assert {(tuple(c["placement"]), c["exit_enabled"]) for c in block["cells"]} == set(
            product(permutations(ROLES), (False, True)))
        assert len({c["opening_sha256"] for c in block["cells"]}) == 1
        assert len({tuple(map(tuple, c["founders"])) for c in block["cells"]}) == 1
        for cell in block["cells"]:
            trace = cell["trace"]
            assert hashlib.sha256(json.dumps(trace, sort_keys=True).encode()).hexdigest() == cell["trace_sha256"]
            assert [t["tick"] for t in trace] == list(range(1, design["ticks"] + 1))
            initial = dict(cell["founders"])
            assert len(initial) == 3 * design["settings"]["founders_per_group"]
            previous, seen = initial, set(initial)
            meal_totals = Counter()
            movement = Counter()
            for row in trace:
                next_living = dict(row["living"])
                assert len(next_living) == len(row["living"])
                assert not (next_living.keys() - previous.keys()) & seen
                assert all(i in (0, 1, 2) for i in next_living.values())
                assert len(row["meals"]) == len(dict(row["meals"]))
                assert dict(row["meals"]).keys() == previous.keys() & initial.keys()
                for pid, units in row["meals"]:
                    assert units in (0, 1, 2)
                    meal_totals[initial[pid]] += units
                moved = set()
                for move in row["moves"]:
                    assert cell["exit_enabled"]
                    origin, dest = move["origin"], move["destination"]
                    assert origin in (0, 1, 2) and dest in (0, 1, 2) and origin != dest
                    assert move["cost"] >= 0 and move["people"]
                    for pid in move["people"]:
                        assert pid not in moved and next_living[pid] == dest
                        if pid in previous:
                            assert previous[pid] == origin
                        moved.add(pid)
                    movement.update(households=1, crossings=len(move["people"]), cost=move["cost"])
                assert {p for p in previous.keys() & next_living.keys()
                        if previous[p] != next_living[p]} == moved & previous.keys()
                seen.update(next_living)
                previous = next_living
            assert cell["movement"] == {k: movement[k] for k in ("households", "crossings", "cost")}
            residents = Counter(previous.values())
            survivors = Counter(initial[pid] for pid in previous if pid in initial)
            assert sorted(cell["placement"]) == sorted(ROLES)
            hold = cell["placement"].index("hereditary")
            assert [s["site"] for s in cell["sites"]] == [0, 1, 2]
            for i, s in enumerate(cell["sites"]):
                role = cell["placement"][i]
                actual = (meal_totals[i], survivors[i], residents[i])
                assert tuple(s[m] for m in METRICS) == actual
                assert s["initial_regime"] == role
                assert s["founders"] == list(initial.values()).count(i)
                assert 0 <= sum(s["funded_policy_selections"].values()) <= design["ticks"]
                if role != "hereditary":
                    db.execute("INSERT INTO observations VALUES (?,?,?,?,?,?,?,?,?)",
                               (block["environment"], block["seed"], i, hold, role,
                                cell["exit_enabled"], *actual))

    totals = {}
    for block in report["blocks"]:
        key = (block["environment"], block["seed"])
        rows = {}
        for gate, site, hold, *deltas in db.execute("""
            SELECT n.gate, n.site, n.hold,
                   n.meals-v.meals, n.survivors-v.survivors, n.residents-v.residents
            FROM observations n INNER JOIN observations v
            USING (environment,seed,site,hold,gate)
            WHERE n.role='neo_monarchy' AND v.role='resident_vote'
                  AND n.environment=? AND n.seed=?
            """, key):
            rows.setdefault((site, hold), {})[gate] = deltas
        assert len(rows) == len(block["contrasts"]) == 6
        assert len({(r["site"], r["hereditary_site"]) for r in block["contrasts"]}) == 6
        for r in block["contrasts"]:
            site, held = r["site"], r["hereditary_site"]
            assert {site, held, r["other_site"]} == {0, 1, 2}
            values = rows[site, held]
            for j, m in enumerate(METRICS):
                a, b = values[0][j], values[1][j]
                expected = {"exit_off": a, "exit_on": b, "interaction": b-a}
                assert r["gaps"][m] == expected
                for label in (block["environment"], "pooled"):
                    for term, x in expected.items():
                        totals.setdefault((label, m, term), []).append(x)
    for (label, m, term), values in totals.items():
        negatives = sum(x < 0 for x in values)
        positives = sum(x > 0 for x in values)
        assert report["summary"][label][m][term] == dict(
            n=len(values), negative=negatives, ties=len(values)-positives-negatives,
            positive=positives, minimum=min(values), maximum=max(values),
            exact_mean=str(Fraction(sum(values), len(values))))
    return len(expected_blocks), db.execute("SELECT COUNT(*) FROM observations").fetchone()[0]


if __name__ == "__main__":
    print("Independent replay ledger and SQL swap checks:", review(json.load(sys.stdin)))
