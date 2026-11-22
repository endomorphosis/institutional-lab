"""Check the retained waitlist traces without loading the implementation."""
from collections import Counter
from fractions import Fraction as F
import json
from pathlib import Path

OPEN = dict(r1="focal",r2="focal",r3="focal",r4="focal",a1="neighbor_a",a2="neighbor_a",
            b1="neighbor_b",b2="neighbor_b",e1="outside",e2="outside")


def review():
    report = json.loads(Path(__file__).with_name("report.json").read_text())
    expected = {
        "reform": ([[],[],[]], [["e1"],["e1","e2"],[]], [4,4,4]),
        "immediate": ([["e1"],["e2"],[]], [[],[],[]], [4,4,3]),
        "waitlist": ([[],["e1"],["e2"]], [["e1"],["e2"],[]], [3,3,3]),
        "waitlist_weak_offer": ([[],[],[]], [["e1"],[],[]], [3,2,1]),
    }
    assert set(report["arms"])==set(expected)
    for name, arm in report["arms"].items():
        admitted, pending, counts = expected[name]
        s,l = dict(OPEN),dict.fromkeys(OPEN,2)
        paid = 0
        crossed = Counter()
        assert len(arm["windows"])==3
        for t,row in enumerate(arm["windows"],1):
            outs = [f"r{t}"] if name!="reform" else []
            ins = admitted[t-1]
            new = [f"e{t}"] if t <= 2 else []
            opening = (pending[t-2] if t > 1 else [])+new
            assert row["applications"]==new and row["pending"]==pending[t-1]
            low = name=="waitlist_weak_offer" and t==2
            assert row["offer"]==int(not low)
            assert row["decisions"]=={i:("withdrawn_offer" if low else "admitted" if i in ins
                                         else "waiting" if i in pending[t-1] else "deadline")
                                      for i in opening}
            wanted = outs+([] if low else opening)
            assert [m["id"] for m in row["moves"]]==wanted
            for m in row["moves"]:
                who = m["id"]
                outcome = "exit" if who in outs else "admitted" if who in ins else "capacity"
                assert m["result"]==outcome and m["origin"]==s[who]
                assert m["destination"]==("outside" if who in outs else "focal")
                step = int(who in outs or who in ins)
                assert m["cost"]==step
                if step:
                    s[who]=m["destination"]
                    l[who]-=step
                    paid+=step
                    crossed[outcome]+=1
            assert min(l.values())>=0 and sum(l.values())+paid==20
            assert s==row["locations"]
            assert counts[t-1]==row["focal"]==sum(v=="focal" for v in s.values())
            assert F(row["receipts"])==row["focal"]*(1 if name=="reform" else F(5,4))
        assert arm["final"]==dict(locations=s,liquid=l,spending=paid,pending=pending[-1])
        assert arm["gross"]==dict(crossed)
    arms = report["arms"]
    assert arms["immediate"]["final"]==arms["waitlist"]["final"]
    assert arms["immediate"]["gross"]==arms["waitlist"]["gross"]
    ds = set()
    for c in report["contrasts"]:
        d=F(c["discount"])
        ds.add(d)
        assert F(c["immediate_gap"])==1+d-d*d/4
        assert F(c["waitlist_gap"])==-(1+d+d*d)/4
        assert F(c["waitlist_premium_at_tie"])==F(1,3)
    assert ds=={F(1),F(9,10),F(1,2)}
    print("Four waitlist arms, identical terminal roster and exact timing contrasts independently verified")


if __name__=="__main__":
    review()
