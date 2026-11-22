"""Independently reconcile every retained movement and levy ledger."""
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

HOME = dict(r1="focal",r2="focal",r3="focal",r4="focal",a1="neighbor_a",a2="neighbor_a",
            b1="neighbor_b",b2="neighbor_b",e1="outside",e2="outside",e3="outside",e4="outside")


def review():
    source = json.loads(Path(__file__).with_name("report.json").read_text())
    assert source["opening_cash_per_person"] == 32
    expected = {"equal_entrant_base": (40,[40,40,30],14),
                "lower_entrant_base": (20,[35,30,20],-11)}
    for profile, (entrant_base,due_by_tick,gap) in expected.items():
        arms = source["arms"][profile]
        for arm_name in ("reform","extract"):
            arm = arms[arm_name]
            extraction = arm_name=="extract"
            assert arm["extract"] is extraction
            assert arm["bases"] == {pid: entrant_base if pid in {"e1","e2"}
                                    else 60-entrant_base if pid in {"e3","e4"} else 40
                                    for pid in HOME}
            r = Fraction(1,4 if extraction else 5)
            assert Fraction(arm["rates"]["focal"])==r
            assert all(Fraction(arm["rates"][s])==0 for s in ("neighbor_a","neighbor_b"))
            doses = Counter()
            balances = dict.fromkeys(HOME,32)
            sites = dict.fromkeys(arm["rates"],0)
            state = dict(HOME)
            for t,row in enumerate(arm["flow"],1):
                if extraction:
                    state[f"r{t}"]="outside"
                    if t<3:
                        state[f"e{t}"]="focal"
                assert row["locations"]==state
                assert row["transport_spending"]==(0 if not extraction else [2,4,5][t-1])
                crossed = [(m["id"],m["result"]) for m in row["moves"]]
                actual = ([(f"r{t}","exit")] if extraction else [])
                if t<3:
                    actual.append((f"e{t}","admitted" if extraction else "capacity"))
                assert crossed==actual
                entries = {entry["person"]:entry for entry in row["journal"]}
                assert len(entries)==len(row["journal"])
                assert set(entries)=={pid for pid,s in state.items() if s!="outside"}
                for i,entry in entries.items():
                    dest=state[i]
                    base=entrant_base if i in {"e1","e2"} else 60-entrant_base if i in {"e3","e4"} else 40
                    assert arm["bases"][i]==base
                    due = base*r if dest=="focal" else 0
                    assert due==Fraction(entry["due"])
                    assert entry["recipient"]==dest and Fraction(entry["paid"])==due
                    assert Fraction(entry["unpaid"])==0 and balances[i]>=due
                    balances[i]-=due
                    sites[dest]+=due
                    doses[i]+=int(dest=="focal")
                assert Fraction(row["net_collected"])==(due_by_tick[t-1] if extraction else 32)
            assert (doses["e1"],doses["e2"])==((3,2) if extraction else (0,0))
            assert balances=={i:Fraction(x) for i,x in arm["remaining_fiscal_cash"].items()}
            assert sites=={i:Fraction(x) for i,x in arm["collections"].items()}
            assert sum(balances.values())+sum(sites.values())==len(HOME)*32
        a,b=(arms[x] for x in ("extract","reform"))
        assert Fraction(a["collections"]["focal"])-Fraction(b["collections"]["focal"])==gap
        assert Fraction(source["contrasts"][profile]["extraction_cash_advantage"])==gap
    print("Four fiscal settlement arms, conserved cash and unchanged movements independently verified")


if __name__=="__main__":
    review()
