"""Audit the synthetic choice frontier without importing the policy or ledger."""
from fractions import Fraction
from itertools import product
import json
from pathlib import Path


def review():
    r = json.loads(Path(__file__).with_name("report.json").read_text())
    attributes = {"e1": (48,1), "e2": (36,2), "e3": (16,9), "e4": (8,8)}
    assert r["attributes"]=={p:dict(levy_base=a,per_window_access_score=g)
                             for p,(a,g) in attributes.items()}
    feasible = {}
    for seq in product(attributes,repeat=4):
        if len(set(seq))!=4:
            continue
        receipts, access = Fraction(60), 0
        for duration,p in zip((3,2,1,0),seq,strict=True):
            base,gain = attributes[p]
            receipts += Fraction(duration*base,4)
            access += duration*gain
        feasible[seq]=(receipts,access)
    counted = {tuple(x["priority"]):(Fraction(x["cash"]),x["access"]) for x in r["all_priorities"]}
    assert len(r["all_priorities"])==len(feasible)==24 and counted==feasible
    assert Fraction(r["base"]["cash"])==96 and r["base"]["access"]==0
    for t,w in enumerate(r["base"]["flow"],1):
        assert w["t"]==t and w["access"]==0 and w["focal_count"]==4 and not w["admitted"]
        assert w["exits"]==0 and Fraction(w["total_focal_cash"])==32*t
    frontier = {p for p,(c,a) in feasible.items() if all(
        cc<c or aa<a or (cc,aa)==(c,a) for cc,aa in feasible.values())}
    assert len(frontier)==11 and set(map(tuple,r["pareto_priorities"]))==frontier
    retained = set()
    for level,x in r["conditional_access_floors"].items():
        eligible = {p:c for p,(c,a) in feasible.items() if a>=int(level)}
        c = max(eligible.values(),default=None)
        assert x["cash"]==(None if c is None else str(c))
        opt = {p for p,v in eligible.items() if v==c}
        assert set(map(tuple,x["priorities"]))==opt
        retained.update(opt)
        assert x["choice"]==("reform_only_feasible" if c is None else
                             "extract" if c>96 else "reform" if c<96 else "tie")
    assert max(a for c,a in feasible.values() if c>96)==37
    assert max(a for c,a in feasible.values())==45
    for x in r["selected_traces"]:
        p = tuple(x["priority"])
        retained.remove(p)
        expected_total = 0
        for t,w in enumerate(x["flow"],1):
            expected = {f"r{n}":10 for n in range(t+1,5)}
            expected.update({i:Fraction(attributes[i][0],4) for i in p[:t]})
            assert {i:Fraction(v) for i,v in w["payments"].items()}==expected
            expected_total+=sum(expected.values())
            assert w["t"]==t and w["transport_spending"]==2*t
            assert w["focal_count"]==4 and w["admitted"]==[p[t-1]] and w["exits"]==1
            assert w["access"]==sum(attributes[i][1] for i in p[:t])
            assert Fraction(w["total_focal_cash"])==expected_total
            assert w["queue"]==(list(p[t:]) if t<3 else [])
            assert w["decisions"]=={i:("admitted" if i==p[t-1] else
                                       "waiting" if t<3 else "deadline") for i in p[t-1:]}
        assert (Fraction(x["cash"]),x["access"])==feasible[p]
    assert not retained
    print("All 24 admission orders and 11 efficient choices independently verified")


if __name__=="__main__":
    review()
