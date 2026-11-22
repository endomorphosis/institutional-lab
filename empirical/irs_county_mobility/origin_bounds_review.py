"""Check the reported odds-response intervals by independently summing losses."""
import csv
from fractions import Fraction as F
from pathlib import Path
import json
import sys

PANEL = {"41051", "41067", "53011"}
HERE = Path(__file__).parent


def lens(path, reverse):
    entries = {}
    with path.open(encoding="latin-1", newline="") as f:
        rows = csv.reader(f)
        assert next(rows)[6] == "n1"
        for s, c, s2, c2, _, _, n, *_ in rows:
            if reverse:
                s, c, s2, c2 = s2, c2, s, c
            i, j = s+c, s2+c2
            # Also retain the within-panel pairs and direction-specific totals.
            home = 1 <= int(s) <= 56 and int(s) not in {3,7,14,43,52} and int(c) > 0
            relevant = home and (i == j or j in PANEL)
            summary = ((i in PANEL and j == "97000" and not reverse)
                       or (i == "97000" and j in PANEL and reverse))
            if relevant or summary:
                assert (i, j) not in entries and int(n) >= 20
                entries[i, j] = int(n)
    return entries


def review(out_path, in_path):
    out = lens(out_path, False)
    inc = lens(in_path, True)
    assert {k: n for k,n in out.items() if k[1] != "97000"} == {
        k: n for k,n in inc.items() if k[0] != "97000"}
    diagonal = {i: n for (i,j),n in out.items() if i == j and i not in PANEL}
    r = json.loads((HERE/"origin_bounds.json").read_text())
    assert len(diagonal) == r["outside_diagonal_count"] == 3140
    floor = sum(diagonal.values())
    assert floor == r["outside_diagonal_floor"] == 126975643
    assert len([1 for i,j in out if i not in PANEL and j in PANEL]) == r["agreeing_visible_routes"]
    arrivals = {f: inc["97000", f]-sum(inc[i, f] for i in PANEL-{f}) for f in PANEL}
    for run in r["runs"]:
        f, k = run["focal"], F(run["multiplier"])
        origin_losses = []
        known = 0
        for i, d in diagonal.items():
            a = out.get((i, f))
            if a:
                known += a
                # At k=m/q, loss is (q-m)*a*d/(m*a+q*d).
                m, q = k.numerator, k.denominator
                origin_losses.append(F((q-m)*a*d, m*a+q*d))
        a = arrivals[f]
        assert run["matched_origins"] == len(origin_losses)
        assert F(run["coverage_fraction"]) == F(known, a)
        cover = run["exterior_bounds"]
        assert cover["covered"] == known and cover["remainder"] == a-known
        assert F(cover["lower"]) == k*a and F(cover["upper"]) == a-sum(origin_losses)
        focal_base = inc["97000", f]+inc[f, f]
        inside_loss = 0
        for i in PANEL:
            origin = out[i, i]+out[i, "97000"]
            focal = out[i, f]
            d = origin-focal
            inside_loss += (1-k)*focal*d/(d+k*focal)
        p = F(r["premium"])
        unpenalized = p*focal_base
        maximum_loss = (1-k)*a
        min_pooled_d = floor+sum(arrivals.values())-a
        min_pooled_loss = (1-k)*a*min_pooled_d/(min_pooled_d+k*a)
        for key, min_loss in (("county_heterogeneous", sum(origin_losses)),
                              ("national_pooled", min_pooled_loss)):
            lo, hi = unpenalized-(1+p)*(inside_loss+maximum_loss), \
                unpenalized-(1+p)*(inside_loss+min_loss)
            assert (lo, hi) == tuple(map(F, run[key+"_gap"]))
            choice = "extract" if lo > 0 else "reform" if hi < 0 else "sign_not_certified"
            assert run[key+"_choice"] == choice
    assert {(a["focal"], a["multiplier"]) for a in r["runs"]} == {
        (f,k) for f in PANEL for k in ("1/2","9/10")}
    print("3,140 diagonals and all six raw-source county/pooling intervals independently verified")


if __name__ == "__main__":
    review(*map(Path, sys.argv[1:]))
