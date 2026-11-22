"""Independent check of threshold and witness arithmetic from frozen evidence."""
import json
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent


def review():
    prior = json.loads((HERE/"origin_bounds.json").read_text())
    baseline = json.loads((HERE/"development.json").read_text())["counties"]
    report = json.loads((HERE/"exposure_frontier.json").read_text())
    p = Fraction(prior["premium"])
    assert p == Fraction(report["premium"])
    found = {}
    for r in prior["runs"]:
        key = (r["focal"], r["multiplier"])
        county, odds = key[0], Fraction(key[1])
        # Independently compute focal inside losses from the frozen panel cells.
        departed = 0
        for origin, table in baseline.items():
            total, a = table["origin_total"], table["outgoing"][county]
            stay_elsewhere = total-a
            departed += a*(1-odds)*stay_elsewhere/(stay_elsewhere+odds*a)
        zero = p*baseline[county]["destination_total"] - (1+p)*departed
        low = r["exterior_baseline"]-Fraction(r["exterior_bounds"]["upper"])
        high = (1-odds)*r["exterior_bounds"]["covered"]
        found[key] = zero, low, high, r["exterior_bounds"]["remainder"]
    seen = set()
    for row in report["rows"]:
        key = row["focal"], row["multiplier"]
        assert key not in seen
        seen.add(key)
        zero, low, high, mass = found[key]
        assert zero == Fraction(row["gap_when_exterior_unchanged"])
        assert (low, high) == tuple(map(Fraction, row["known_full_loss"]))
        cap = (1-Fraction(key[1]))*mass
        assert cap == Fraction(row["unresolved_loss_at_limit"])
        test_ratios = set()
        for bound in row["thresholds"]:
            u = Fraction(bound["unresolved_loss_ratio"])
            test_ratios.add(u)
            for name, loss in (("extract_if_coverage_below", high),
                               ("reform_if_coverage_above", low)):
                c = Fraction(bound[name])
                assert (c*loss+u*cap)*(1+p) == zero
        assert test_ratios == {0, Fraction(1,2), Fraction(9,10), 1}
    assert seen == set(found)
    witnessed = {}
    k = Fraction(9,10)
    for w in report["witnesses"]:
        f, scenario = w["focal"], w["scenario"]
        zero, low, high, a = found[f, str(k)]
        d = Fraction(w["anonymous_row_nonfocal_mass"])
        u, c = Fraction(w["unresolved_loss_ratio"]), Fraction(w["covered_exposure_fraction"])
        actual_retained = (a+d)*k*a/(k*a+d)
        lost = a-actual_retained
        assert lost == (1-k)*a*u
        l, h = map(Fraction, w["extraction_gap"])
        assert l == zero-(1+p)*(c*high+lost)
        assert h == zero-(1+p)*(c*low+lost)
        assert (f, scenario) not in witnessed
        witnessed[f, scenario] = "extract" if l > 0 else "reform" if h < 0 else "sign_not_certified"
        assert witnessed[f, scenario] == w["choice"]
    assert len(witnessed) == 9
    assert witnessed["41067","moderate_finite_unresolved_response"] == "extract"
    assert witnessed["41067","strong_finite_unresolved_response"] == "reform"
    print("Six threshold families and nine finite exposure scenarios independently reconciled")


if __name__ == "__main__":
    review()
