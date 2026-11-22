"""Independent arithmetic check of the retained report against the two raw files."""
import csv
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).parent
SITES = ("41051", "41067", "53011")
DOMESTIC = "97000"
X = "outside"


def read(path, expected_hash):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected_hash
    selected = {}
    with path.open(encoding="latin-1", newline="") as f:
        lines = csv.reader(f)
        assert next(lines)[6] == "n1"
        for a, b, c, d, _, _, count, *_ in lines:
            i, j = a+b, c+d
            if i in SITES and (j in SITES or j == DOMESTIC):
                assert (i, j) not in selected and int(count) >= 20
                selected[i, j] = int(count)
    assert len(selected) == 12
    return selected


def row_reallocate(table, focal, multiplier):
    result = {}
    for origin, row in table.items():
        mass = sum(row.values())
        p = Fraction(row[focal], mass)
        remain = mass*(1-p)
        focal_post = mass * multiplier*p / ((1-p)+multiplier*p)
        other_change = (mass-focal_post)/remain if remain else 1
        result[origin] = {j: row[j]*other_change for j in (*SITES, X)}
        result[origin][focal] = focal_post
    return result


def reconcile(table, m, f):
    value = {name: Fraction(v) for name, v in m.items()}
    focal_start = sum(table[f].values())
    external_in, external_out = sum(table[X][j] for j in SITES), sum(table[i][X] for i in SITES)
    assert value == dict(
        focal_start=focal_start, focal_stay=table[f][f],
        focal_departures=focal_start-table[f][f], focal_outside_departures=table[f][X],
        focal_internal_arrivals=sum(table[i][f] for i in SITES if i != f),
        focal_outside_arrivals=table[X][f],
        focal_end=sum(row[f] for row in table.values()),
        panel_start=sum(sum(table[i].values()) for i in SITES),
        panel_end=sum(sum(row[j] for j in SITES) for row in table.values()),
        panel_arrivals=external_in, panel_departures=external_out,
    )
    assert value["panel_end"]-value["panel_start"] == external_in-external_out
    return value["focal_end"]


def review(out_path, in_path):
    expected = json.loads((HERE/"design.json").read_text())["sources_2022_2023"]
    out = read(out_path, expected["outflow"]["sha256"])
    incoming = read(in_path, expected["inflow"]["sha256"])
    table = {}
    admissions = {}
    for i in SITES:
        table[i] = {j: out[i, j] for j in SITES}
        assert all(table[i][j] == incoming[j, i] for j in SITES)
        table[i][X] = out[i, DOMESTIC] - sum(table[i][j] for j in SITES if i != j)
        admissions[i] = incoming[i, DOMESTIC] - sum(incoming[i, j] for j in SITES if i != j)
    r = json.loads((HERE/"open_policy.json").read_text())
    premium = Fraction(r["premium"])
    scenarios = set()
    crossings = {}
    for run in r["runs"]:
        focal, s, k = run["focal"], run["exterior_stayers"], Fraction(run["multiplier"])
        assert (focal, s, k) not in scenarios
        scenarios.add((focal,s,k))
        table[X] = {**admissions, X: s}
        change = row_reallocate(table, focal, k)
        pre = reconcile(table, run["reform"], focal)
        post = reconcile(change, run["extraction"], focal)
        assert [sum(row.values()) for row in table.values()] == [
            sum(row.values()) for row in change.values()]
        advantage = post*(1+premium)-pre
        assert advantage == Fraction(run["extraction_receipt_advantage"])
        assert run["choice"] == ("extract" if advantage > 0 else "reform" if advantage < 0 else "tie")
        frontier = run["frontier"]
        table[X][X] = 0
        zero = sum(row[focal] for row in row_reallocate(table, focal, k).values())
        infinity = post-change[X][focal]+k*table[X][focal]
        assert Fraction(frontier["endpoint_at_zero"]) == zero
        assert Fraction(frontier["endpoint_in_limit"]) == infinity
        assert Fraction(frontier["premium_tie_at_zero"]) == pre/zero-1
        assert Fraction(frontier["premium_tie_in_limit"]) == pre/infinity-1
        target = pre/(1+premium)
        if infinity < target < zero:
            assert frontier["choice_region"] == "extract_below_reform_above"
            root = Fraction(frontier["continuous_stayers_tie"])
            table[X][X] = root
            assert sum(row[focal] for row in row_reallocate(table, focal, k).values()) == target
            floor = root.numerator//root.denominator
            for n, sign in ((floor, 1), (floor+1, -1)):
                table[X][X] = n
                assert sign*(sum(row[focal] for row in row_reallocate(table, focal, k).values())-target) > 0
            crossings[focal, str(k)] = floor
        else:
            assert frontier["continuous_stayers_tie"] is None
            assert frontier["choice_region"] == ("all_reform" if target > zero else "all_extract")
    assert len(scenarios) == 18
    assert crossings == {("41051","9/10"): 20824, ("41067","9/10"): 100045}
    print("18 raw-source ledgers independently reconciled; two exact policy crossings verified")


if __name__ == "__main__":
    review(*map(Path, sys.argv[1:]))
