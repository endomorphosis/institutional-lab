"""Independent Decimal scoring from 2024/2025 delimited counts, not package ingest."""
import csv
from decimal import Decimal as D, localcontext
import json
from math import isclose
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
US = "0100000US"


def read(path, selected):
    rows = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="|"):
            g = row["GEO_ID"]
            if g in selected:
                assert g not in rows
                rows[g] = [int(row[f"B07001_E{i:03}"]) for i in range(1, 97)]
    assert set(rows) == selected
    return rows


def review():
    p = json.loads((HERE / "packet.json").read_text())
    result = json.loads((HERE / "report.json").read_text())
    states = p["geographies"]
    geography = set(states) | {US}
    prior = read(ROOT / "empirical/residential_mobility/raw/acsdt1y2024-b07001.dat", geography)
    target = read(HERE / "observed/state_excerpt.dat", geography)
    assert all(sum(target[g][j] for g in states) == target[US][j] for j in range(96))
    with localcontext() as ctx:
        ctx.prec = 60
        a = D("0.8910513350292882")
        names = ["state_age", "national_age", "frozen_blend"]
        totals = [D(0)]*3
        state_mean = [D(0)]*3
        pooled = [[D(0)]*5 for _ in names]
        for g in states:
            losses = [D(0)]*3
            for i in range(1, 16):
                ix = [i+16*c for c in range(1, 6)]
                n = target[g][i]
                measured = [D(target[g][k])/n for k in ix]
                local = [D(prior[g][k])/prior[g][i] for k in ix]
                national = [D(prior[US][k])/prior[US][i] for k in ix]
                blended = [a*x+(1-a)*y for x,y in zip(local,national)]
                for j, pred in enumerate((local, national, blended)):
                    losses[j] += n*sum((q-x)**2 for q,x in zip(measured,pred))
                    for k, x in enumerate(pred):
                        pooled[j][k] += n*x
            for j, v in enumerate(losses):
                totals[j] += v
                state_mean[j] += v/target[g][0]
                assert isclose(float(v/target[g][0]), result["by_state"][g]["score"][names[j]],
                               rel_tol=1e-13, abs_tol=1e-17)
            # All published per-state winners here are strict, well outside the
            # rounding floor of the independent Decimal calculation.
            best, second = sorted(losses)[:2]
            assert second-best > D("1e-40")
            assert result["by_state"][g]["winners"] == [names[losses.index(best)]]
        mass = target[US][0]
        for j, m in enumerate(names):
            pooled_score = sum(((x-target[US][16*(k+1)])/mass)**2
                               for k,x in enumerate(pooled[j]))
            expected = (totals[j]/mass, state_mean[j]/len(states), pooled_score)
            found = result["metrics"][m]
            for key, v in zip(("population_weighted_within_cell", "equal_state_within_cell",
                               "nationally_pooled"), expected):
                assert isclose(float(v), found[key], rel_tol=1e-13, abs_tol=1e-17)
    return len(states)*15


if __name__ == "__main__":
    print("Independent Decimal scoring cells:", review())
